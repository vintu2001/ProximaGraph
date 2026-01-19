import os
import pandas as pd
from elasticsearch import Elasticsearch

from config import settings

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INTERACTIONS_PATH = os.path.join(BASE_DIR, "data", "interactions.csv")


def load_interactions() -> pd.DataFrame:
    return pd.read_csv(INTERACTIONS_PATH)


def get_graph(es: Elasticsearch, user_id: str, depth: int = 1) -> dict:
    interactions_df = load_interactions()

    direct = interactions_df[
        (interactions_df["user_id_1"] == user_id) |
        (interactions_df["user_id_2"] == user_id)
    ]

    neighbor_ids = set()
    for _, row in direct.iterrows():
        neighbor_ids.add(row["user_id_1"])
        neighbor_ids.add(row["user_id_2"])
    neighbor_ids.discard(user_id)

    if depth >= 2:
        second_hop = interactions_df[
            (interactions_df["user_id_1"].isin(neighbor_ids)) |
            (interactions_df["user_id_2"].isin(neighbor_ids))
        ]
        for _, row in second_hop.iterrows():
            neighbor_ids.add(row["user_id_1"])
            neighbor_ids.add(row["user_id_2"])
        neighbor_ids.discard(user_id)

    all_ids = list(neighbor_ids) + [user_id]

    res = es.mget(index=settings.ELASTIC_INDEX_USERS, ids=all_ids)
    id_to_doc = {}
    for doc in res["docs"]:
        if doc.get("found"):
            id_to_doc[doc["_id"]] = doc["_source"]

    nodes = [
        {
            "id": uid,
            "name": id_to_doc.get(uid, {}).get("name", uid),
            "group": id_to_doc.get(uid, {}).get("cluster_id", 0),
        }
        for uid in all_ids
    ]

    all_ids_set = set(all_ids)
    edge_df = interactions_df[
        interactions_df["user_id_1"].isin(all_ids_set) &
        interactions_df["user_id_2"].isin(all_ids_set)
    ]

    links = [
        {
            "source": row["user_id_1"],
            "target": row["user_id_2"],
            "weight": float(row["interaction_weight"]),
        }
        for _, row in edge_df.iterrows()
    ]

    return {"nodes": nodes, "links": links}
