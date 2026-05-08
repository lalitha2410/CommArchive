from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime
from bson import ObjectId

ChannelType = Literal["email", "sms", "chat", "social", "voice"]

class LogBase(BaseModel):
    channel: ChannelType
    sender: str
    recipient: str
    subject: Optional[str] = None
    body: str
    timestamp: Optional[datetime] = None
    metadata: Optional[dict] = {}

class LogCreate(LogBase):
    pass

class LogUpdate(BaseModel):
    subject: Optional[str] = None
    body: Optional[str] = None
    metadata: Optional[dict] = None

class LogResponse(LogBase):
    id: str
    created_at: datetime
    indexed: bool = False

    class Config:
        populate_by_name = True

class LogFilter(BaseModel):
    channel: Optional[ChannelType] = None
    sender: Optional[str] = None
    recipient: Optional[str] = None
    keyword: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None

class PaginatedResponse(BaseModel):
    total: int
    page: int
    page_size: int
    results: list
