from fastapi import APIRouter, Query
from typing import Optional
from app.services.search_service import fulltext_search

router = APIRouter()

@router.get("/")
async def search_logs(
    q: str = Query(..., description="Full-text search query"),
    channel: Optional[str] = Query(None),
    sender: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
):
    """
    Full-text search across all archived communication logs using Elasticsearch.
    Supports relevance scoring, fuzzy matching, and result highlighting.
    """
    return await fulltext_search(q, channel, sender, page, page_size)
