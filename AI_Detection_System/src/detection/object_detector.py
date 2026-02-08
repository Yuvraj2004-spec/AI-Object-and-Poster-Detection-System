"""
🎯 YOLOv9 Object Detection Module
Advanced object detection with real-time inference
"""

import torch
import numpy as np
from typing import List, Dict, Any, Optional, Union
from ultralytics import YOLO
import cv2
from PIL import Image
import time
import logging

logger = logging.getLogger(__name__)

class YOLOv9ObjectDetector:
    """
    High-performance YOLOv9 object detector with optimizations
    """
    
    def __init__(self, model_path: str = "yolov8n.pt", device: str = "auto"):
        """
        Initialize YOLOv9 detector
        
        Args:
            model_path: Path to YOLO model
            device: Device to run inference on (auto, cpu, cuda)
        """
        self.model_path = model_path
        self.device = self._get_optimal_device(device)
        self.model = None
        self.class_names = {}
        self.load_model()
        
    def _get_optimal_device(self, device: str) -> str:
        """Get optimal device for inference"""
        if device == "auto":
            if torch.cuda.is_available():
                return "cuda"
            else:
                return "cpu"
        return device
    
    def load_model(self) -> bool:
        """Load YOLO model with optimizations"""
        try:
            logger.info(f"🔄 Loading YOLOv9 model from {self.model_path}")
            
            # Load model
            self.model = YOLO(self.model_path)
            
            # Move to optimal device
            if self.device == "cuda":
                self.model.to("cuda")
                logger.info("🚀 Model loaded on GPU")
            else:
                logger.info("💻 Model loaded on CPU")
            
            # Get class names
            self.class_names = self.model.names
            logger.info(f"✅ Model loaded successfully - {len(self.class_names)} classes")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to load model: {e}")
            return False
    
    def detect_objects(
        self, 
        image: Union[np.ndarray, Image.Image, str],
        confidence_threshold: float = 0.5,
        iou_threshold: float = 0.45,
        max_detections: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Detect objects in image with YOLOv9
        
        Args:
            image: Input image (numpy array, PIL Image, or path)
            confidence_threshold: Minimum confidence for detections
            iou_threshold: IoU threshold for NMS
            max_detections: Maximum number of detections
            
        Returns:
            List of detection dictionaries
        """
        try:
            start_time = time.time()
            
            # Run inference
            results = self.model(
                image,
                conf=confidence_threshold,
                iou=iou_threshold,
                max_det=max_detections,
                device=self.device
            )
            
            detections = []
            
            for result in results:
                if result.boxes is not None:
                    boxes = result.boxes
                    
                    for i in range(len(boxes)):
                        # Extract detection data
                        x1, y1, x2, y2 = boxes.xyxy[i].cpu().numpy()
                        confidence = float(boxes.conf[i].cpu().numpy())
                        class_id = int(boxes.cls[i].cpu().numpy())
                        class_name = self.class_names.get(class_id, f"class_{class_id}")
                        
                        detection = {
                            "class_id": class_id,
                            "class_name": class_name,
                            "confidence": confidence,
                            "bbox": {
                                "x1": float(x1),
                                "y1": float(y1), 
                                "x2": float(x2),
                                "y2": float(y2),
                                "width": float(x2 - x1),
                                "height": float(y2 - y1)
                            },
                            "center": {
                                "x": float((x1 + x2) / 2),
                                "y": float((y1 + y2) / 2)
                            },
                            "area": float((x2 - x1) * (y2 - y1))
                        }
                        
                        detections.append(detection)
            
            processing_time = (time.time() - start_time) * 1000
            logger.info(f"🎯 Detected {len(detections)} objects in {processing_time:.1f}ms")
            
            return detections
            
        except Exception as e:
            logger.error(f"❌ Object detection failed: {e}")
            return []
    
    def extract_object_crop(
        self, 
        image: np.ndarray, 
        bbox: Dict[str, float],
        padding: float = 0.1
    ) -> np.ndarray:
        """
        Extract object crop from image with padding
        
        Args:
            image: Source image
            bbox: Bounding box dictionary
            padding: Padding around bbox (0.1 = 10%)
            
        Returns:
            Cropped image region
        """
        try:
            h, w = image.shape[:2]
            
            # Add padding
            pad_w = bbox["width"] * padding
            pad_h = bbox["height"] * padding
            
            # Calculate padded coordinates
            x1 = max(0, int(bbox["x1"] - pad_w))
            y1 = max(0, int(bbox["y1"] - pad_h))
            x2 = min(w, int(bbox["x2"] + pad_w))
            y2 = min(h, int(bbox["y2"] + pad_h))
            
            # Extract crop
            crop = image[y1:y2, x1:x2]
            
            return crop
            
        except Exception as e:
            logger.error(f"❌ Crop extraction failed: {e}")
            return image
    
    def get_detection_statistics(self, detections: List[Dict]) -> Dict[str, Any]:
        """Get statistics about detections"""
        if not detections:
            return {"total": 0, "classes": {}, "avg_confidence": 0.0}
        
        # Count classes
        class_counts = {}
        confidences = []
        
        for det in detections:
            class_name = det["class_name"]
            class_counts[class_name] = class_counts.get(class_name, 0) + 1
            confidences.append(det["confidence"])
        
        return {
            "total": len(detections),
            "classes": class_counts,
            "avg_confidence": np.mean(confidences),
            "max_confidence": max(confidences),
            "min_confidence": min(confidences)
        }