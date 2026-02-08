# Detection Package
from .detector import ObjectDetector, PosterDetector, BaseDetector, create_detector
from .models import (
    Detection, DetectionResult, BoundingBox, DetectionType, 
    ModelInfo, ProcessingStats, TrainingConfig
)

__all__ = [
    'ObjectDetector', 'PosterDetector', 'BaseDetector', 'create_detector',
    'Detection', 'DetectionResult', 'BoundingBox', 'DetectionType',
    'ModelInfo', 'ProcessingStats', 'TrainingConfig'
]