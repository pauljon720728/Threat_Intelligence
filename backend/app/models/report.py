from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.base import Base

class ThreatReport(Base):
    __tablename__ = "threat_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(Text, nullable=False)
    source = Column(String, nullable=False)
    date = Column(DateTime, default=datetime.utcnow)
    severity = Column(String, nullable=True) # TextBlob calculated severity
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Relationship back to the user who submitted it
    submitter = relationship("User")
