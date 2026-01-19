import json
import os

import pandas as pd
from elasticsearch import Elasticsearch
from elasticsearch.helpers import bulk

ES_URL = os.getenv("ELASTICSEARCH_URL", "http://localhost:9200")
ES_USER = os.getenv("ELASTICSEARCH_USERNAME", "elastic")
ES_PASS = os.getenv("ELASTIC_PASSWORD", "")
INDEX_NAME = os.getenv("ELASTIC_INDEX_USERS", "users")
USERS_PATH = "../data/users.json"
USER_FEATURES_PATH = "../data/processed/user_features.parquet"

INDEX_CONFIG = {
    "settings": {
        "analysis": {
            "analyzer": {
                "proximagraph_analyzer": {
                    "type": "custom",
                    "tokenizer": "standard",
                    "filter": [
                        "lowercase",
                        "asciifolding",
                        "stop",
                        "proximagraph_stemmer",
                        "proximagraph_synonyms",
                    ],
                }
            },
            "filter": {
                "proximagraph_stemmer": {
                    "type": "stemmer",
                    "language": "english",
                },
                "proximagraph_synonyms": {
                    "type": "synonym",
                    "synonyms": [
                        "dev, developer, engineer",
                        "ai, artificial intelligence, ml, machine learning",
                        "js, javascript",
                        "ux, ui, design, designer",
                    ],
                },
            },
        }
    },
    "mappings": {
        "properties": {
            "user_id":        {"type": "keyword"},
            "name":           {"type": "text", "analyzer": "proximagraph_analyzer"},
            "bio":            {"type": "text", "analyzer": "proximagraph_analyzer"},
            "location":       {"type": "keyword"},
            "interests":      {"type": "keyword"},
            "age":            {"type": "integer"},
            "follower_count": {"type": "integer"},
            "is_verified":    {"type": "boolean"},
            "cluster_id":     {"type": "integer"},
        }
    },
}


def get_client() -> Elasticsearch:
    return Elasticsearch(
        ES_URL,
        basic_auth=(ES_USER, ES_PASS),
        verify_certs=False,
    )


def create_index(es: Elasticsearch) -> None:
    if es.indices.exists(index=INDEX_NAME):
        es.indices.delete(index=INDEX_NAME)
    es.indices.create(
        index=INDEX_NAME,
        settings=INDEX_CONFIG["settings"],
        mappings=INDEX_CONFIG["mappings"],
    )
    print(f"Index '{INDEX_NAME}' created.")


def generate_actions(users_list: list, features_lookup: dict):
    for user in users_list:
        uid = user["user_id"]
        features = features_lookup.get(uid, {})
        doc = {
            "user_id": uid,
            "name": user.get("name", ""),
            "bio": user.get("bio", ""),
            "location": user.get("location", ""),
            "interests": user.get("interests", []),
            "age": user.get("age", 0),
            "follower_count": user.get("follower_count", 0),
            "is_verified": user.get("is_verified", False),
            "cluster_id": features.get("cluster_id", -1),
        }
        yield {
            "_index": INDEX_NAME,
            "_id": uid,
            "_source": doc,
        }


def main():
    print("Loading users...")
    with open(USERS_PATH) as f:
        users_list = json.load(f)

    print("Loading processed features...")
    features_df = pd.read_parquet(USER_FEATURES_PATH)
    features_lookup = {
        row["user_id"]: row.to_dict()
        for _, row in features_df.iterrows()
    }

    es = get_client()
    create_index(es)

    print("Bulk indexing...")
    success, failed = bulk(
        es,
        generate_actions(users_list, features_lookup),
        chunk_size=500,
        request_timeout=60,
    )
    print(f"Indexed {success} documents, {failed} failures.")


if __name__ == "__main__":
    main()
