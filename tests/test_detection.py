"""
Tests for the detection system
"""

import pytest
import asyncio
from pathlib import Path
import numpy as np
from PIL import Image

import sys
sys.path.append(str(Path(__file__).parent.parent / "src"))

from detection.detector import ObjectDetector, PosterDetector
from detection.models import DetectionType, Detection, BoundingBox
from utils.image_processor import ImageProcessor

class TestDetection:
    """Test detection functionality"""
    
    @pytest.fixture
    def sample_image(self):
        """Create a sample test image"""
        # Create a simple RGB image
        image = Image.new('RGB', (640, 480), color='blue')
        return image
    
    @pytest.fixture
    def object_detector(self):
        """Create object detector instance"""
        return ObjectDetector()
    
    @pytest.fixture
    def poster_detector(self):
        """Create poster detector instance"""
        return PosterDetector()
    
    @pytest.fixture
    def image_processor(self):
        """Create image processor instance"""
        return ImageProcessor()
    
    @pytest.mark.asyncio
    async def test_object_detection(self, object_detector, sample_image):
        """Test object detection"""
        result = await object_detector.detect(sample_image)
        
        assert result is not None
        assert hasattr(result, 'detections')
        assert hasattr(result, 'processing_time_ms')
        assert result.detection_type == DetectionType.OBJECTS
        assert result.processing_time_ms >= 0
    
    @pytest.mark.asyncio
    async def test_poster_detection(self, poster_detector, sample_image):
        """Test poster detection"""
        result = await poster_detector.detect(sample_image)
        
        assert result is not None
        assert hasattr(result, 'detections')
        assert result.detection_type == DetectionType.POSTERS
    
    def test_bounding_box(self):
        """Test bounding box functionality"""
        bbox = BoundingBox(x1=10, y1=20, x2=100, y2=150)
        
        assert bbox.width == 90
        assert bbox.height == 130
        assert bbox.center == (55, 85)
        assert bbox.area == 11700
    
    def test_detection_model(self):
        """Test detection data model"""
        bbox = BoundingBox(x1=10, y1=20, x2=100, y2=150)
        detection = Detection(
            class_id=1,
            class_name="person",
            confidence=0.85,
            bbox=bbox
        )
        
        assert detection.class_id == 1
        assert detection.class_name == "person"
        assert detection.confidence == 0.85
        assert detection.bbox == bbox
    
    @pytest.mark.asyncio
    async def test_image_processing(self, image_processor, sample_image):
        """Test image processing utilities"""
        # Test image enhancement
        enhanced = image_processor.enhance_image(sample_image)
        assert enhanced is not None
        assert enhanced.size == sample_image.size
        
        # Test image resizing
        resized = image_processor.resize_image(sample_image, (320, 240))
        assert resized.size[0] <= 320
        assert resized.size[1] <= 240
        
        # Test base64 conversion
        b64_string = image_processor.image_to_base64(sample_image)
        assert b64_string.startswith('data:image/')
        
        # Test base64 back to image
        converted_image = image_processor.base64_to_image(b64_string)
        assert converted_image.size == sample_image.size
    
    @pytest.mark.asyncio
    async def test_annotation_drawing(self, image_processor, sample_image):
        """Test drawing annotations on images"""
        # Create mock detections
        detections = [
            Detection(
                class_id=0,
                class_name="person",
                confidence=0.9,
                bbox=BoundingBox(x1=100, y1=100, x2=200, y2=250)
            ),
            Detection(
                class_id=1,
                class_name="car",
                confidence=0.75,
                bbox=BoundingBox(x1=300, y1=150, x2=450, y2=300)
            )
        ]
        
        annotated = await image_processor.draw_annotations(sample_image, detections)
        
        assert annotated is not None
        assert annotated.size == sample_image.size

class TestAPI:
    """Test API functionality"""
    
    def test_health_endpoint(self):
        """Test health check endpoint"""
        # This would test the actual API endpoints
        # For now, just a placeholder
        assert True
    
    def test_detection_endpoint(self):
        """Test detection API endpoint"""
        # This would test the detection API
        # For now, just a placeholder
        assert True

class TestCLI:
    """Test CLI functionality"""
    
    def test_cli_help(self):
        """Test CLI help output"""
        # This would test the CLI interface
        # For now, just a placeholder
        assert True

if __name__ == "__main__":
    pytest.main([__file__])