from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class ThreatSourceBase(BaseModel):
    name: str
    url: str
    source_type: str
    is_active: bool = True

class ThreatSourceCreate(ThreatSourceBase):
    pass

class ThreatSourceRead(ThreatSourceBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class SystemLogRead(BaseModel):
    id: int
    action: str
    user_id: Optional[int]
    details: Optional[str]
    timestamp: datetime
    
    class Config:
        from_attributes = True

class PaginatedResponse(BaseModel):
    total: int
    page: int
    size: int
    items: List
