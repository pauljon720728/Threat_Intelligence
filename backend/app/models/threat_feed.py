from sqlalchemy import Column, Integer, String, Text, DateTime, Enum
import enum
from datetime import datetime
from app.db.base import Base

class SourceTypeEnum(str, enum.Enum):
    rss = "rss"
    api = "api"
    forum = "forum"

class ThreatArticle(Base):
    __tablename__ = "threat_articles"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True, nullable=False)
    content = Column(Text, nullable=True) # Cleaned text
    raw_content = Column(Text, nullable=True) # Original HTML/Text
    url = Column(String, unique=True, index=True, nullable=False)
    source_name = Column(String, nullable=False)
    source_type = Column(Enum(SourceTypeEnum), default=SourceTypeEnum.rss)
    published_at = Column(DateTime, nullable=True)
    hash_id = Column(String, unique=True, index=True, nullable=False) # SHA-256 for deduplication
    created_at = Column(DateTime, default=datetime.utcnow)
