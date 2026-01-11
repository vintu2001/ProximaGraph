from functools import lru_cache

import numpy as np
import pandas as pd
import redis
import xgboost as xgb
from elasticsearch import Elasticsearch

from config import settings


@lru_cache(maxsize=1)
def get_es_client() -> Elasticsearch:
    return Elasticsearch(
        settings.ELASTICSEARCH_URL,
        basic_auth=(settings.ELASTICSEARCH_USERNAME, settings.ELASTIC_PASSWORD),
        verify_certs=settings.ELASTIC_VERIFY_CERTS,
    )


@lru_cache(maxsize=1)
def get_redis_client() -> redis.Redis:
    return redis.Redis(
        host=settings.REDIS_HOST,
        port=settings.REDIS_PORT,
        db=settings.REDIS_DB,
        password=settings.REDIS_PASSWORD,
        decode_responses=True,
    )


@lru_cache(maxsize=1)
def get_xgb_model() -> xgb.Booster:
    booster = xgb.Booster()
    booster.load_model("models/xgb_model.json")
    return booster


@lru_cache(maxsize=1)
def get_als_embeddings() -> dict:
    df = pd.read_parquet("data/processed/als_embeddings.parquet")
    return {row["id"]: np.array(row["features"]) for _, row in df.iterrows()}
