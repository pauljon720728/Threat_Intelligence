from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
from typing import List, Optional

from app.db.session import get_db
from app.models.admin import ThreatSource
from app.schemas.admin import ThreatSourceCreate, ThreatSourceRead, PaginatedResponse
from app.models.user import User, RoleEnum
from app.api.deps import get_current_active_user, RequireRole

router = APIRouter()

@router.get("/", response_model=PaginatedResponse)
async def get_sources(
    q: Optional[str] = None,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(RequireRole([RoleEnum.admin]))
):
    offset = (page - 1) * size
    
    count_stmt = select(func.count()).select_from(ThreatSource)
    if q:
        count_stmt = count_stmt.where(ThreatSource.name.ilike(f"%{q}%"))
    total = (await db.execute(count_stmt)).scalar()
    
    stmt = select(ThreatSource).order_by(ThreatSource.created_at.desc())
    if q:
        stmt = stmt.where(ThreatSource.name.ilike(f"%{q}%"))
        
    stmt = stmt.offset(offset).limit(size)
    items = (await db.execute(stmt)).scalars().all()
    
    # We return raw dictionaries or Pydantic models in items. 
    # FastAPI handles the conversion based on response_model recursively if defined,
    # but since PaginatedResponse uses List (Any), we parse them here.
    parsed_items = [ThreatSourceRead.model_validate(item) for item in items]
    
    return PaginatedResponse(total=total, page=page, size=size, items=parsed_items)

@router.post("/", response_model=ThreatSourceRead)
async def create_source(
    source_in: ThreatSourceCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(RequireRole([RoleEnum.admin]))
):
    source = ThreatSource(**source_in.model_dump())
    db.add(source)
    await db.commit()
    await db.refresh(source)
    return source

@router.delete("/{source_id}")
async def delete_source(
    source_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(RequireRole([RoleEnum.admin]))
):
    stmt = select(ThreatSource).where(ThreatSource.id == source_id)
    source = (await db.execute(stmt)).scalar_one_or_none()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
        
    db.delete(source)
    await db.commit()
    return {"msg": "Deleted successfully"}
