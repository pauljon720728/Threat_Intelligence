from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
from typing import Optional

from app.db.session import get_db
from app.models.threat_feed import ThreatArticle
from app.schemas.threat import ThreatArticleDetail, ThreatPaginatedResponse
from app.models.user import User, RoleEnum
from app.api.deps import get_current_active_user, RequireRole
from app.services.aggregator import sync_threat_feeds

router = APIRouter()

@router.get("/", response_model=ThreatPaginatedResponse)
async def get_threats(
    source_name: Optional[str] = None,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Fetch a paginated list of threat articles.
    """
    offset = (page - 1) * size
    
    # Base query for count
    count_stmt = select(func.count()).select_from(ThreatArticle)
    if source_name:
        count_stmt = count_stmt.where(ThreatArticle.source_name == source_name)
        
    total_result = await db.execute(count_stmt)
    total = total_result.scalar()
    
    # Base query for items
    stmt = select(ThreatArticle).order_by(ThreatArticle.published_at.desc().nullslast())
    if source_name:
        stmt = stmt.where(ThreatArticle.source_name == source_name)
        
    stmt = stmt.offset(offset).limit(size)
    result = await db.execute(stmt)
    items = result.scalars().all()
    
    return ThreatPaginatedResponse(
        total=total,
        page=page,
        size=size,
        items=items
    )

@router.get("/{article_id}", response_model=ThreatArticleDetail)
async def get_threat_detail(
    article_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Fetch full details of a specific threat article.
    """
    stmt = select(ThreatArticle).where(ThreatArticle.id == article_id)
    result = await db.execute(stmt)
    article = result.scalar_one_or_none()
    
    if not article:
        raise HTTPException(status_code=404, detail="Threat article not found")
        
    return article

@router.post("/sync")
async def trigger_sync(
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(RequireRole([RoleEnum.admin, RoleEnum.security_analyst]))
):
    """
    Manually trigger the threat intelligence aggregation process.
    Requires admin or security analyst role.
    """
    # Since sync_threat_feeds is async and requires a session, it's a bit tricky to pass 
    # the request DB session to a background task because the session might close before 
    # the task finishes. For production, a dedicated async task runner or a new session 
    # should be instantiated. For now, we await it synchronously or manage session manually.
    
    # To keep it simple for this demonstration, we'll run it and wait for the result.
    new_count = await sync_threat_feeds(db)
    
    return {"msg": f"Sync completed successfully", "new_articles": new_count}
