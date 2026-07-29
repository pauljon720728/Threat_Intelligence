from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.schemas.ai import AIAnalysisRequest, AIAnalysisResponse, SummarizationRequest, SummarizationResponse, RecommendationRequest, RecommendationResponse, XAIExplanationRequest, XAIExplanationResponse
from app.services.ai.transformer_engine import ai_engine
from app.services.ai.summarizer_engine import threat_summarizer
from app.services.ai.recommendation_engine import threat_recommender
from app.services.ai.explainer_engine import xai_engine
from app.db.session import get_db
from app.models.threat_feed import ThreatArticle
from app.models.user import User, RoleEnum
from app.api.deps import get_current_active_user, RequireRole

router = APIRouter()

@router.post("/analyze", response_model=AIAnalysisResponse)
async def analyze_text(
    request: AIAnalysisRequest,
    current_user: User = Depends(get_current_active_user)
):
    """
    Analyze raw text using the specified Transformer model.
    """
    try:
        response = ai_engine.analyze(request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analyze/article/{article_id}", response_model=AIAnalysisResponse)
async def analyze_article(
    article_id: int,
    request: AIAnalysisRequest, # Still takes model_type in body
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Convenience endpoint to fetch an article by ID from the database and analyze it.
    """
    stmt = select(ThreatArticle).where(ThreatArticle.id == article_id)
    result = await db.execute(stmt)
    article = result.scalar_one_or_none()
    
    if not article:
        raise HTTPException(status_code=404, detail="Threat article not found")
        
    text_to_analyze = article.content if article.content else article.title
    
    # Overwrite the request text with the article text
    request.text = text_to_analyze
    
    try:
        response = ai_engine.analyze(request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/summarize", response_model=SummarizationResponse)
async def summarize_text(
    request: SummarizationRequest,
    current_user: User = Depends(get_current_active_user)
):
    """
    Generate structured summaries from the provided text using instruction-tuned Transformers.
    """
    try:
        response = threat_summarizer.summarize(request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/summarize/article/{article_id}", response_model=SummarizationResponse)
async def summarize_article(
    article_id: int,
    request: SummarizationRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Fetch an article from the database and generate structured summaries.
    """
    stmt = select(ThreatArticle).where(ThreatArticle.id == article_id)
    result = await db.execute(stmt)
    article = result.scalar_one_or_none()
    
    if not article:
        raise HTTPException(status_code=404, detail="Threat article not found")
        
    request.text = article.content if article.content else article.title
    
    try:
        response = threat_summarizer.summarize(request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/recommend", response_model=RecommendationResponse)
async def recommend_actions(
    request: RecommendationRequest,
    current_user: User = Depends(get_current_active_user)
):
    """
    Generate dynamic recommendations based on threat context using Hybrid rule+generative engine.
    """
    try:
        response = threat_recommender.recommend(request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/recommend/article/{article_id}", response_model=RecommendationResponse)
async def recommend_from_article(
    article_id: int,
    request: RecommendationRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Fetch an article from the database and generate threat recommendations.
    """
    stmt = select(ThreatArticle).where(ThreatArticle.id == article_id)
    result = await db.execute(stmt)
    article = result.scalar_one_or_none()
    
    if not article:
        raise HTTPException(status_code=404, detail="Threat article not found")
        
    request.text = article.content if article.content else article.title
    
    try:
        response = threat_recommender.recommend(request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/explain", response_model=XAIExplanationResponse)
async def explain_actions(
    request: XAIExplanationRequest,
    current_user: User = Depends(get_current_active_user)
):
    """
    Generate Explainable AI insights for a given threat text.
    """
    try:
        response = xai_engine.explain(request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/explain/article/{article_id}", response_model=XAIExplanationResponse)
async def explain_from_article(
    article_id: int,
    request: XAIExplanationRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Fetch an article from the database and run Explainable AI on it.
    """
    stmt = select(ThreatArticle).where(ThreatArticle.id == article_id)
    result = await db.execute(stmt)
    article = result.scalar_one_or_none()
    
    if not article:
        raise HTTPException(status_code=404, detail="Threat article not found")
        
    request.text = article.content if article.content else article.title
    
    try:
        response = xai_engine.explain(request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
