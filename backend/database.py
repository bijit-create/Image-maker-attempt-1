"""
Database configuration and models for Educational Image Translation
"""

from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Float, Boolean, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.sql import func
from contextlib import contextmanager
from typing import Generator
import asyncio

from backend.config import settings

# Database setup
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Database Models
class TranslationJob(Base):
    """Translation job tracking"""
    __tablename__ = "translation_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True)
    source_language = Column(String, nullable=False)
    target_language = Column(String, nullable=False)
    status = Column(String, default="pending")  # pending, processing, completed, failed
    input_file_path = Column(String)
    output_file_path = Column(String)
    quality_score = Column(Float)
    compliance_score = Column(Float)
    processing_time = Column(Float)
    error_message = Column(Text)
    metadata = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class QualityGateResult(Base):
    """Quality gate validation results"""
    __tablename__ = "quality_gate_results"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, index=True)
    gate_id = Column(String, nullable=False)
    description = Column(String)
    required = Column(Boolean, default=True)
    passed = Column(Boolean, default=False)
    score = Column(Float)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class PerformanceMetric(Base):
    """Performance metrics tracking"""
    __tablename__ = "performance_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, index=True)
    metric_name = Column(String, nullable=False)
    target_value = Column(String)
    observed_value = Column(String)
    status = Column(String)  # achieved, below_target, above_target
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ContextSession(Base):
    """Context engineering session tracking"""
    __tablename__ = "context_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, unique=True, index=True)
    task_type = Column(String, nullable=False)
    context_content = Column(Text)
    validation_score = Column(Float)
    token_count = Column(Integer)
    compression_ratio = Column(Float)
    files = Column(JSON)
    metadata = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

# Database dependency
@contextmanager
def get_db() -> Generator[Session, None, None]:
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

async def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)
