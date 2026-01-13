import numpy as np
import xgboost as xgb
from elasticsearch import Elasticsearch

from config import settings

FEATURE_NAMES = [
    "als_sim",
    "cluster_match",
    "interest_overlap",
    "fc_ratio",
    "loc_match",
    "age_delta",
]


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)


def build_feature_vector(user1: dict, user2: dict, emb1, emb2) -> list:
    als_sim = (
        cosine_similarity(emb1, emb2) if emb1 is not None and emb2 is not None else 0.0
    )
    cluster_match = int(user1.get("cluster_id", -1) == user2.get("cluster_id", -2))

    interests1 = set(user1.get("interests", []))
    interests2 = set(user2.get("interests", []))
    interest_overlap = len(interests1 & interests2)

    fc1 = max(user1.get("follower_count", 1), 1)
    fc2 = max(user2.get("follower_count", 1), 1)
    fc_ratio = min(fc1, fc2) / max(fc1, fc2)

    loc_match = int(user1.get("location", "") == user2.get("location", ""))
    age_delta = abs(user1.get("age", 30) - user2.get("age", 30))

    return [als_sim, cluster_match, interest_overlap, fc_ratio, loc_match, age_delta]


def get_user_doc(es: Elasticsearch, user_id: str):
    try:
        res = es.get(index=settings.ELASTIC_INDEX_USERS, id=user_id)
        return res["_source"]
    except Exception:
        return None


def get_candidates(es: Elasticsearch, user: dict, size: int = 100) -> list:
    body = {
        "query": {
            "bool": {
                "should": [
                    {"terms": {"interests": user.get("interests", [])}},
                    {"term": {"cluster_id": user.get("cluster_id", -1)}},
                ]
            }
        },
        "size": size,
    }
    res = es.search(index=settings.ELASTIC_INDEX_USERS, body=body)
    return [h["_source"] for h in res["hits"]["hits"]]


def get_recommendations(
    es: Elasticsearch,
    booster: xgb.Booster,
    als_embeddings: dict,
    user_id: str,
    top_n: int = 10,
) -> dict:
    user = get_user_doc(es, user_id)
    if user is None:
        return {"user_id": user_id, "recommendations": []}

    candidates = get_candidates(es, user, size=100)
    user_emb = als_embeddings.get(user_id)

    feature_rows = []
    candidate_meta = []

    for candidate in candidates:
        cid = candidate["user_id"]
        if cid == user_id:
            continue
        cand_emb = als_embeddings.get(cid)
        fv = build_feature_vector(user, candidate, user_emb, cand_emb)
        feature_rows.append(fv)
        candidate_meta.append(candidate)

    if not feature_rows:
        return {"user_id": user_id, "recommendations": []}

    dmatrix = xgb.DMatrix(np.array(feature_rows), feature_names=FEATURE_NAMES)
    scores = booster.predict(dmatrix)

    ranked = sorted(zip(scores, candidate_meta), key=lambda x: x[0], reverse=True)

    recommendations = []
    for score, candidate in ranked[:top_n]:
        cid = candidate["user_id"]
        cand_emb = als_embeddings.get(cid)
        als_s = (
            cosine_similarity(user_emb, cand_emb)
            if user_emb is not None and cand_emb is not None
            else 0.0
        )
        recommendations.append({
            "user_id": cid,
            "name": candidate.get("name", ""),
            "similarity_score": round(float(score), 4),
            "als_score": round(als_s, 4),
            "content_score": round(float(score), 4),
            "cluster_match": user.get("cluster_id") == candidate.get("cluster_id"),
        })

    return {"user_id": user_id, "recommendations": recommendations}
