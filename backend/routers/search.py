from fastapi import APIRouter, Depends, Query
from elasticsearch import Elasticsearch

from dependencies import get_es_client
from search_service import search_users

router = APIRouter(tags=["search"])


@router.get("/search")
def search(
    q: str = Query(..., min_length=1, max_length=200),
    size: int = Query(10, ge=1, le=100),
    from_: int = Query(0, ge=0, alias="from"),
    es: Elasticsearch = Depends(get_es_client),
):
    return search_users(es, q, size, from_)
