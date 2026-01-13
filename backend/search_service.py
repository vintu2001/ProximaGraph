from elasticsearch import Elasticsearch
from config import settings


def search_users(es: Elasticsearch, query: str, size: int = 10, from_: int = 0) -> dict:
    body = {
        "query": {
            "multi_match": {
                "query": query,
                "fields": ["name^2", "bio", "location", "interests"],
                "type": "best_fields",
                "fuzziness": "AUTO",
            }
        },
        "from": from_,
        "size": size,
    }
    response = es.search(index=settings.ELASTIC_INDEX_USERS, body=body)
    hits = response["hits"]
    results = [
        {
            "user_id": h["_source"]["user_id"],
            "name": h["_source"]["name"],
            "bio": h["_source"]["bio"],
            "location": h["_source"]["location"],
            "interests": h["_source"]["interests"],
            "score": round(h["_score"], 4),
        }
        for h in hits["hits"]
    ]
    return {
        "query": query,
        "total": hits["total"]["value"],
        "took_ms": response["took"],
        "results": results,
    }
