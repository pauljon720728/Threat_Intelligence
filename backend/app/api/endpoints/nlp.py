from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.schemas.nlp import NLPExtractRequest, EntityExtractionResponse
from app.services.nlp.entity_extractor import nlp_extractor
from app.db.session import get_db
from app.models.threat_feed import ThreatArticle
from app.models.user import User
from app.api.deps import get_current_active_user

router = APIRouter()

@router.post("/extract", response_model=EntityExtractionResponse)
async def extract_entities(
    request: NLPExtractRequest,
    current_user: User = Depends(get_current_active_user)
):
    """
    Extract cyber entities from the provided text and highlight them.
    """
    try:
        entities, highlighted = nlp_extractor.extract_all(request.text)
        return EntityExtractionResponse(
            original_text=request.text,
            highlighted_text=highlighted,
            entities=entities
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/extract/article/{article_id}", response_model=EntityExtractionResponse)
async def extract_article_entities(
    article_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Fetch a stored threat article and extract its cyber entities.
    """
    stmt = select(ThreatArticle).where(ThreatArticle.id == article_id)
    result = await db.execute(stmt)
    article = result.scalar_one_or_none()
    
    if not article:
        raise HTTPException(status_code=404, detail="Threat article not found")
        
    text_to_extract = article.content if article.content else article.title
    
    try:
        entities, highlighted = nlp_extractor.extract_all(text_to_extract)
        return EntityExtractionResponse(
            original_text=text_to_extract,
            highlighted_text=highlighted,
            entities=entities
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
