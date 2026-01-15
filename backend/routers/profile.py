from fastapi import APIRouter, Depends, HTTPException
from elasticsearch import Elasticsearch

from dependencies import get_es_client
from config import settings

router = APIRouter(tags=["profile"])


@router.get("/user-profile/{user_id}")
def user_profile(
    user_id: str,
    es: Elasticsearch = Depends(get_es_client),
):
    try:
        res = es.get(index=settings.ELASTIC_INDEX_USERS, id=user_id)
        return res["_source"]
    except Exception:
        raise HTTPException(status_code=404, detail="User not found")
