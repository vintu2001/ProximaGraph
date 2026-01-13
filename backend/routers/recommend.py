from fastapi import APIRouter, Depends, Query
from elasticsearch import Elasticsearch
import xgboost as xgb

from dependencies import get_es_client, get_xgb_model, get_als_embeddings
from rec_service import get_recommendations

router = APIRouter(tags=["recommend"])


@router.get("/recommend/{user_id}")
def recommend(
    user_id: str,
    top_n: int = Query(10, ge=1, le=50),
    es: Elasticsearch = Depends(get_es_client),
    booster: xgb.Booster = Depends(get_xgb_model),
    als_embeddings: dict = Depends(get_als_embeddings),
):
    return get_recommendations(es, booster, als_embeddings, user_id, top_n)
