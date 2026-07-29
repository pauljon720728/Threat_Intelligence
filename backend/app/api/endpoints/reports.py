from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import desc
from datetime import datetime
from pydantic import BaseModel
from typing import List, Optional
from textblob import TextBlob

from app.db.session import get_db
from app.models.report import ThreatReport
from app.api.deps import get_current_active_user, get_current_admin_user
from app.models.user import User

router = APIRouter()

class ReportCreate(BaseModel):
    title: str
    source: str
    date: Optional[str] = None

class ReportResponse(BaseModel):
    id: int
    title: str
    source: str
    date: datetime
    severity: str
    user_id: int

    class Config:
        from_attributes = True

def calculate_severity(text: str) -> str:
    analysis = TextBlob(text)
    score = analysis.sentiment.polarity
    if score <= -0.5: return "Critical"
    if score < 0.0: return "High"
    if score == 0.0: return "Medium"
    return "No Threat"

@router.post("/", response_model=ReportResponse)
async def create_report(
    report: ReportCreate, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    severity = calculate_severity(report.title)
    db_report = ThreatReport(
        title=report.title,
        source=report.source,
        severity=severity,
        user_id=current_user.id
    )
    db.add(db_report)
    await db.commit()
    await db.refresh(db_report)
    return db_report

@router.get("/", response_model=dict)
async def get_reports(
    skip: int = 0, 
    limit: int = 100, 
    q: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # If admin, fetch all. If normal user, fetch only theirs.
    query = select(ThreatReport).order_by(desc(ThreatReport.date))
    
    if not current_user.is_superuser:
        query = query.where(ThreatReport.user_id == current_user.id)
        
    if q:
        query = query.where(ThreatReport.title.ilike(f"%{q}%"))
        
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    reports = result.scalars().all()
    
    return {"items": reports, "total": len(reports)}

@router.delete("/{report_id}")
async def delete_report(
    report_id: int, 
    db: AsyncSession = Depends(get_db),
    current_admin: User = Depends(get_current_admin_user)
):
    # Only admins can delete for now
    result = await db.execute(select(ThreatReport).where(ThreatReport.id == report_id))
    db_report = result.scalar_one_or_none()
    if not db_report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    await db.delete(db_report)
    await db.commit()
    return {"msg": "Deleted successfully"}
