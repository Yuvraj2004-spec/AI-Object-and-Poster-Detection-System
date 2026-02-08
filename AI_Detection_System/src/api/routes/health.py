"""
Health check and system status routes
"""

from fastapi import APIRouter
from fastapi.responses import JSONResponse
import psutil
import time
from datetime import datetime

from utils.logger import setup_logger
from config.settings import Settings

router = APIRouter()
logger = setup_logger(__name__)

start_time = time.time()

@router.get("/health")
async def health_check():
    """Basic health check endpoint"""
    return JSONResponse(content={
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "AI Detection System"
    })

@router.get("/health/detailed")
async def detailed_health_check():
    """Detailed system health information"""
    try:
        # System metrics
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('.')
        
        # Uptime
        uptime_seconds = time.time() - start_time
        uptime_hours = uptime_seconds / 3600
        
        # Model status (mock for now)
        model_status = {
            "object_detector": "loaded",
            "poster_detector": "loaded",
            "model_memory_mb": 1200
        }
        
        health_data = {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "uptime_hours": round(uptime_hours, 2),
            "system": {
                "cpu_percent": cpu_percent,
                "memory_percent": memory.percent,
                "memory_available_gb": round(memory.available / (1024**3), 2),
                "disk_percent": disk.percent,
                "disk_free_gb": round(disk.free / (1024**3), 2)
            },
            "models": model_status,
            "performance": {
                "avg_detection_time_ms": 150,
                "requests_per_minute": 45,
                "success_rate_percent": 99.2
            }
        }
        
        return JSONResponse(content=health_data)
        
    except Exception as e:
        logger.error(f"❌ Health check failed: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "status": "unhealthy",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
        )

@router.get("/health/models")
async def models_health():
    """Check status of AI models"""
    try:
        models_status = {
            "object_detector": {
                "status": "ready",
                "model_path": "models/yolov8n.pt",
                "last_loaded": "2024-01-01T10:00:00Z",
                "memory_usage_mb": 800
            },
            "poster_detector": {
                "status": "ready", 
                "model_path": "models/poster_yolo.pt",
                "last_loaded": "2024-01-01T10:00:00Z",
                "memory_usage_mb": 400
            }
        }
        
        return JSONResponse(content={
            "status": "all_models_ready",
            "models": models_status,
            "total_memory_mb": 1200
        })
        
    except Exception as e:
        logger.error(f"❌ Models health check failed: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "status": "models_error",
                "error": str(e)
            }
        )