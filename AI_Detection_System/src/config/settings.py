"""
Application settings and configuration
"""

import os
from pathlib import Path
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    """Application configuration settings"""
    
    # Server settings
    HOST: str = Field(default="0.0.0.0", env="HOST")
    PORT: int = Field(default=8000, env="PORT")
    DEBUG: bool = Field(default=False, env="DEBUG")
    
    # Security settings
    SECRET_KEY: str = Field(default="your-secret-key-here", env="SECRET_KEY")
    ALLOWED_ORIGINS: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8000", "http://localhost:8080", "http://127.0.0.1:8000", "http://127.0.0.1:8080"],
        env="ALLOWED_ORIGINS"
    )
    
    # Paths
    PROJECT_ROOT: Path = Field(default_factory=lambda: Path(__file__).parent.parent.parent)
    MODELS_DIR: Path = Field(default_factory=lambda: Path("models"))
    DATA_DIR: Path = Field(default_factory=lambda: Path("data"))
    UPLOADS_DIR: Path = Field(default_factory=lambda: Path("data/images/uploads"))
    OUTPUTS_DIR: Path = Field(default_factory=lambda: Path("outputs"))
    LOGS_DIR: Path = Field(default_factory=lambda: Path("logs"))
    
    # Model settings
    DEFAULT_OBJECT_MODEL: str = Field(default="yolov8n.pt", env="DEFAULT_OBJECT_MODEL")
    DEFAULT_POSTER_MODEL: str = Field(default="poster_yolo.pt", env="DEFAULT_POSTER_MODEL")
    MODEL_CONFIDENCE_THRESHOLD: float = Field(default=0.5, env="MODEL_CONFIDENCE_THRESHOLD")
    MAX_IMAGE_SIZE: int = Field(default=1920, env="MAX_IMAGE_SIZE")
    
    # Processing settings
    MAX_BATCH_SIZE: int = Field(default=10, env="MAX_BATCH_SIZE")
    MAX_FILE_SIZE_MB: int = Field(default=10, env="MAX_FILE_SIZE_MB")
    PROCESSING_TIMEOUT_SECONDS: int = Field(default=30, env="PROCESSING_TIMEOUT_SECONDS")
    
    # Database settings (for future use)
    DATABASE_URL: Optional[str] = Field(default=None, env="DATABASE_URL")
    
    # Logging settings
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    LOG_FILE: Optional[str] = Field(default=None, env="LOG_FILE")
    
    # Performance settings
    ENABLE_GPU: bool = Field(default=True, env="ENABLE_GPU")
    MAX_WORKERS: int = Field(default=4, env="MAX_WORKERS")
    
    # Feature flags
    ENABLE_CACHING: bool = Field(default=True, env="ENABLE_CACHING")
    ENABLE_METRICS: bool = Field(default=True, env="ENABLE_METRICS")
    ENABLE_TRAINING: bool = Field(default=False, env="ENABLE_TRAINING")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Create necessary directories if they don't exist"""
        directories = [
            self.MODELS_DIR,
            self.DATA_DIR, 
            self.UPLOADS_DIR,
            self.OUTPUTS_DIR,
            self.LOGS_DIR
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    @property
    def object_model_path(self) -> Path:
        """Get full path to object detection model"""
        return self.MODELS_DIR / self.DEFAULT_OBJECT_MODEL
    
    @property
    def poster_model_path(self) -> Path:
        """Get full path to poster detection model"""
        return self.MODELS_DIR / self.DEFAULT_POSTER_MODEL
    
    @property
    def max_file_size_bytes(self) -> int:
        """Get max file size in bytes"""
        return self.MAX_FILE_SIZE_MB * 1024 * 1024
    
    def get_model_config(self) -> dict:
        """Get model configuration dictionary"""
        return {
            "object_model": str(self.object_model_path),
            "poster_model": str(self.poster_model_path),
            "confidence_threshold": self.MODEL_CONFIDENCE_THRESHOLD,
            "max_image_size": self.MAX_IMAGE_SIZE,
            "enable_gpu": self.ENABLE_GPU
        }
    
    def get_server_config(self) -> dict:
        """Get server configuration dictionary"""
        return {
            "host": self.HOST,
            "port": self.PORT,
            "debug": self.DEBUG,
            "allowed_origins": self.ALLOWED_ORIGINS
        }

# Global settings instance
settings = Settings()