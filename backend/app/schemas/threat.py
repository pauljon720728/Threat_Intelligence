from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.models.threat_feed import SourceTypeEnum

class ThreatArticleBase(BaseModel):
    title: str
    url: str
    source_name: str
    source_type: SourceTypeEnum
    published_at: Optional[datetime] = None
    created_at: datetime

class ThreatArticleList(ThreatArticleBase):
    id: int
    # Excluding content to keep the list lightweight
    class Config:
        from_attributes = True

class ThreatArticleDetail(ThreatArticleBase):
    id: int
    content: Optional[str] = None
    raw_content: Optional[str] = None
    class Config:
        from_attributes = True

class ThreatPaginatedResponse(BaseModel):
    total: int
    page: int
    size: int
    items: List[ThreatArticleList]
