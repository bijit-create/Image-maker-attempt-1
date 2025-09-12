"""
FastAPI Backend for Educational Image Translation
Main application entry point with NCERT compliance and Indic script support
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import uvicorn
import structlog
from pathlib import Path

from backend.config import settings
from backend.routers import translation, ocr, quality, context, health
from backend.database import init_db
# from backend.services.context_manager import ContextManager  # Will be integrated later
from backend.services.translation_service import TranslationService
from backend.services.ocr_service import OCRService
from backend.middleware.error_handler import ErrorHandlerMiddleware
from backend.middleware.logging import LoggingMiddleware

# Configure structured logging
logger = structlog.get_logger()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    logger.info("Starting Educational Image Translation API")
    
    # Initialize database
    await init_db()
    
    # Initialize services
    # app.state.context_manager = ContextManager()  # Will be integrated later
    app.state.translation_service = TranslationService()
    app.state.ocr_service = OCRService()
    
    logger.info("Application startup complete")
    
    yield
    
    logger.info("Shutting down Educational Image Translation API")

# Create FastAPI application
app = FastAPI(
    title="Educational Image Translation API",
    description="AI-powered translation of educational images with NCERT compliance and Indic script support",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs" if settings.DEBUG else None,
    redoc_url="/api/redoc" if settings.DEBUG else None,
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(LoggingMiddleware)
app.add_middleware(ErrorHandlerMiddleware)

# Include routers
app.include_router(health.router, prefix="/api/health", tags=["health"])
app.include_router(translation.router, prefix="/api/translation", tags=["translation"])
app.include_router(ocr.router, prefix="/api/ocr", tags=["ocr"])
app.include_router(quality.router, prefix="/api/quality", tags=["quality"])
app.include_router(context.router, prefix="/api/context", tags=["context"])

# Serve static files (frontend build)
if settings.SERVE_STATIC:
    app.mount("/", StaticFiles(directory="dist", html=True), name="static")

@app.get("/api")
async def root():
    """API root endpoint"""
    return {
        "message": "Educational Image Translation API",
        "version": "1.0.0",
        "docs": "/api/docs",
        "health": "/api/health"
    }

if __name__ == "__main__":
    uvicorn.run(
        "backend.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info",
        access_log=settings.DEBUG,
    )
