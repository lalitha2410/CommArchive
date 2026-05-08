from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from datetime import datetime
from app.models.log import LogCreate, LogUpdate, LogFilter
from app.services import log_service

router = APIRouter()

@router.post("/", status_code=201)
async def create_log(log: LogCreate):
    """Ingest a new communication log into the archive."""
    result = await log_service.create_log(log)
    return result

@router.get("/")
async def list_logs(
    channel: Optional[str] = Query(None, description="Filter by channel: email, sms, chat, social, voice"),
    sender: Optional[str] = Query(None),
    recipient: Optional[str] = Query(None),
    keyword: Optional[str] = Query(None, description="Search in subject and body"),
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
):
    """List and filter archived communication logs."""
    filters = LogFilter(
        channel=channel,
        sender=sender,
        recipient=recipient,
        keyword=keyword,
        date_from=date_from,
        date_to=date_to,
    )
    return await log_service.get_logs(filters, page, page_size)

@router.get("/{log_id}")
async def get_log(log_id: str):
    """Retrieve a single archived log by ID."""
    log = await log_service.get_log(log_id)
    if not log:
        raise HTTPException(status_code=404, detail="Log not found")
    return log

@router.patch("/{log_id}")
async def update_log(log_id: str, update: LogUpdate):
    """Update metadata or body of an archived log."""
    log = await log_service.update_log(log_id, update)
    if not log:
        raise HTTPException(status_code=404, detail="Log not found")
    return log

@router.delete("/{log_id}", status_code=204)
async def delete_log(log_id: str):
    """Delete an archived log from MongoDB and Elasticsearch."""
    deleted = await log_service.delete_log(log_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Log not found")
