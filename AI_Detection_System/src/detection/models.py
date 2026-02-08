"""
Data models for detection system
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Tuple
from enum import Enum
from datetime import datetime

class DetectionType(str, Enum):
    """Types of detection supported"""
    OBJECTS = "objects"
    POSTERS = "posters"

class BoundingBox(BaseModel):
    """Bounding box coordinates"""
    x1: float = Field(..., description="Top-left x coordinate")
    y1: float = Field(..., description="Top-left y coordinate") 
    x2: float = Field(..., description="Bottom-right x coordinate")
    y2: float = Field(..., description="Bottom-right y coordinate")
    
    @property
    def width(self) -> float:
        return self.x2 - self.x1
    
    @property
    def height(self) -> float:
        return self.y2 - self.y1
    
    @property
    def center(self) -> Tuple[float, float]:
        return ((self.x1 + self.x2) / 2, (self.y1 + self.y2) / 2)
    
    @property
    def area(self) -> float:
        return self.width * self.height

class Detection(BaseModel):
    """Single detection result with enhanced analysis"""
    class_id: int = Field(..., description="Class ID of detected object")
    class_name: str = Field(..., description="Human-readable class name")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Detection confidence score")
    bbox: BoundingBox = Field(..., description="Bounding box coordinates")
    additional_info: Optional[dict] = Field(None, description="Enhanced analysis information including brands, characteristics, colors")
    
class DetectionResult(BaseModel):
    """Complete detection results for an image"""
    detections: List[Detection] = Field(default_factory=list, description="List of detected objects")
    image_width: int = Field(..., description="Original image width")
    image_height: int = Field(..., description="Original image height")
    detection_type: DetectionType = Field(..., description="Type of detection performed")
    processing_time_ms: float = Field(..., description="Processing time in milliseconds")
    model_name: str = Field(..., description="Name of the model used")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Detection timestamp")
    result_id: Optional[str] = Field(None, description="Unique result identifier")
    
    @property
    def detection_count(self) -> int:
        return len(self.detections)
    
    @property
    def average_confidence(self) -> float:
        if not self.detections:
            return 0.0
        return sum(d.confidence for d in self.detections) / len(self.detections)
    
    @property
    def high_confidence_detections(self, threshold: float = 0.8) -> List[Detection]:
        return [d for d in self.detections if d.confidence >= threshold]

class ModelInfo(BaseModel):
    """Information about a detection model"""
    name: str = Field(..., description="Model name")
    path: str = Field(..., description="Path to model file")
    type: DetectionType = Field(..., description="Type of detection")
    input_size: Tuple[int, int] = Field(..., description="Model input dimensions")
    classes: List[str] = Field(..., description="List of class names")
    loaded: bool = Field(False, description="Whether model is loaded")
    memory_usage_mb: Optional[float] = Field(None, description="Memory usage in MB")

class ProcessingStats(BaseModel):
    """Processing performance statistics"""
    total_detections: int = Field(0, description="Total number of detections performed")
    average_processing_time_ms: float = Field(0.0, description="Average processing time")
    success_rate: float = Field(0.0, description="Success rate percentage")
    uptime_hours: float = Field(0.0, description="System uptime in hours")
    memory_usage_percent: float = Field(0.0, description="Memory usage percentage")
    
class TrainingConfig(BaseModel):
    """Configuration for model training"""
    dataset_path: str = Field(..., description="Path to training dataset")
    epochs: int = Field(100, description="Number of training epochs")
    batch_size: int = Field(16, description="Training batch size")
    learning_rate: float = Field(0.001, description="Learning rate")
    validation_split: float = Field(0.2, description="Validation dataset split")
    model_architecture: str = Field("yolov8n", description="Model architecture")
    image_size: int = Field(640, description="Training image size")
    augmentation: bool = Field(True, description="Enable data augmentation")