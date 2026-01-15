from fastapi import APIRouter, Depends, Query
from elasticsearch import Elasticsearch

from dependencies import get_es_client
from graph_service import get_graph

router = APIRouter(tags=["graph"])


@router.get("/graph/{user_id}")
def graph(
    user_id: str,
    depth: int = Query(1, ge=1, le=3),
    es: Elasticsearch = Depends(get_es_client),
):
    return get_graph(es, user_id, depth)
