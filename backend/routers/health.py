"""
Health check router for monitoring and status
"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Dict, Any
import time
import psutil
import platform

from backend.config import settings

router = APIRouter()

class HealthResponse(BaseModel):
    """Health check response model"""
    status: str
    version: str
    timestamp: float
    uptime: float
    system: Dict[str, Any]
    services: Dict[str, str]

class DetailedHealthResponse(HealthResponse):
    """Detailed health check with system metrics"""
    memory: Dict[str, float]
    cpu: Dict[str, float]
    disk: Dict[str, float]

# Store startup time for uptime calculation
startup_time = time.time()

@router.get("/", response_model=HealthResponse)
async def health_check():
    """Basic health check endpoint"""
    current_time = time.time()
    
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        timestamp=current_time,
        uptime=current_time - startup_time,
        system={
            "platform": platform.system(),
            "python_version": platform.python_version(),
            "machine": platform.machine()
        },
        services={
            "translation": "available",
            "ocr": "available", 
            "quality_gates": "available",
            "context_engine": "available"
        }
    )

@router.get("/detailed", response_model=DetailedHealthResponse)
async def detailed_health_check():
    """Detailed health check with system metrics"""
    current_time = time.time()
    
    # Get system metrics
    memory = psutil.virtual_memory()
    cpu_percent = psutil.cpu_percent(interval=1)
    disk = psutil.disk_usage('/')
    
    return DetailedHealthResponse(
        status="healthy",
        version="1.0.0", 
        timestamp=current_time,
        uptime=current_time - startup_time,
        system={
            "platform": platform.system(),
            "python_version": platform.python_version(),
            "machine": platform.machine(),
            "cpu_count": psutil.cpu_count()
        },
        services={
            "translation": "available",
            "ocr": "available",
            "quality_gates": "available", 
            "context_engine": "available"
        },
        memory={
            "total_mb": memory.total / 1024 / 1024,
            "available_mb": memory.available / 1024 / 1024,
            "used_percent": memory.percent
        },
        cpu={
            "usage_percent": cpu_percent,
            "load_avg": psutil.getloadavg()[0] if hasattr(psutil, 'getloadavg') else 0
        },
        disk={
            "total_gb": disk.total / 1024 / 1024 / 1024,
            "free_gb": disk.free / 1024 / 1024 / 1024,
            "used_percent": (disk.used / disk.total) * 100
        }
    )

@router.get("/ready")
async def readiness_check():
    """Kubernetes readiness probe endpoint"""
    # Check if critical services are ready
    services_ready = True
    
    # TODO: Add actual service health checks
    # - Database connectivity
    # - Model loading status
    # - External service availability
    
    if services_ready:
        return {"status": "ready"}
    else:
        return {"status": "not_ready"}, 503

@router.get("/live")
async def liveness_check():
    """Kubernetes liveness probe endpoint"""
    return {"status": "alive"}
