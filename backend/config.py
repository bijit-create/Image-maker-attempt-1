"""
Configuration settings for the Educational Image Translation backend
"""

from pydantic_settings import BaseSettings
from typing import List, Optional
import os
from pathlib import Path

class Settings(BaseSettings):
    """Application settings"""
    
    # API Configuration
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = False
    SECRET_KEY: str = "your-secret-key-change-this"
    
    # CORS
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
    # Database
    DATABASE_URL: str = "sqlite:///./educational_translation.db"
    
    # File Storage
    UPLOAD_DIR: Path = Path("uploads")
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: List[str] = [".svg", ".png", ".jpg", ".jpeg", ".pdf"]
    
    # Translation Settings
    TRANSLATION_MODEL: str = "indictrans2"
    SUPPORTED_LANGUAGES: List[str] = [
        "hi", "ta", "te", "kn", "ml", "bn", "gu", "mr", "pa", "or", "as", "ur", "sa"
    ]
    DEFAULT_SOURCE_LANG: str = "en"
    
    # OCR Settings
    OCR_ENGINE: str = "tesseract"
    OCR_CONFIDENCE_THRESHOLD: float = 0.85
    
    # Context Engineering
    CONTEXT_PACK_PATH: Path = Path("context_pack.json")
    NCERT_GLOSSARY_DIR: Path = Path("docs/context/glossary")
    
    # Performance
    MAX_CONCURRENT_REQUESTS: int = 10
    REQUEST_TIMEOUT: int = 30
    CACHE_TTL: int = 3600
    
    # Quality Gates
    GEOMETRY_TOLERANCE: float = 1e-6
    TERMINOLOGY_ACCURACY_REQUIRED: float = 1.0
    TRANSLATION_QUALITY_THRESHOLD: float = 0.95
    
    # Monitoring
    ENABLE_METRICS: bool = True
    METRICS_PORT: int = 9090
    
    # Static Files
    SERVE_STATIC: bool = True
    
    # Development
    AUTO_RELOAD: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Create settings instance
settings = Settings()

# Ensure upload directory exists
settings.UPLOAD_DIR.mkdir(exist_ok=True)
