import os
import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from app.api.endpoints import auth, threats, ai, nlp
from app.core.config import settings
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.services.aggregator import sync_threat_feeds
from app.db.session import AsyncSessionLocal
from app.db.base import Base
from app.db.session import engine

# Configure structured logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.PROJECT_NAME,
    docs_url=None if os.getenv("ENVIRONMENT") == "production" else "/docs",
    redoc_url=None if os.getenv("ENVIRONMENT") == "production" else "/redoc"
)

frontend_url = os.getenv("FRONTEND_URL", "http://localhost")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[frontend_url], # Strict CORS based on env var
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Exception Handlers for Production Safety
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled server error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal Server Error"},
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.warning(f"Validation error: {exc}")
    return JSONResponse(
        status_code=422,
        content={"detail": "Invalid Request Data"},
    )

from app.api.endpoints.admin import sources as admin_sources
from app.api.endpoints import reports

app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(threats.router, prefix="/threats", tags=["threats"])
app.include_router(ai.router, prefix="/ai", tags=["ai"])
app.include_router(nlp.router, prefix="/nlp", tags=["nlp"])
app.include_router(admin_sources.router, prefix="/admin/sources", tags=["admin-sources"])
app.include_router(reports.router, prefix="/admin/reports", tags=["reports"])

scheduler = AsyncIOScheduler()

async def scheduled_sync():
    async with AsyncSessionLocal() as db:
        await sync_threat_feeds(db)

@app.on_event("startup")
async def on_startup():
    async with engine.begin() as conn:
        # For development only: Create tables
        await conn.run_sync(Base.metadata.create_all)
    
    # Start the scheduler to sync feeds every hour
    scheduler.add_job(scheduled_sync, 'interval', hours=1)
    scheduler.start()
