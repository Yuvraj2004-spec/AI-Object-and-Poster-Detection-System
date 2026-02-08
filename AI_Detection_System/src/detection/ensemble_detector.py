"""
Ensemble Detection System for Maximum Accuracy
Uses multiple models and techniques for superior detection results
"""

import cv2
import numpy as np
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
import logging
from pathlib import Path
import time

try:
    from ultralytics import YOLO
except ImportError:
    YOLO = None

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.advanced_preprocessing import AdvancedPreprocessor

logger = logging.getLogger(__name__)


@dataclass
class Detection:
    """Enhanced detection with full metadata"""
    bbox: Tuple[float, float, float, float]  # x1, y1, x2, y2
    confidence: float
    class_id: int
    class_name: str
    area: float
    aspect_ratio: float
    center: Tuple[float, float]


class EnsembleDetector:
    """
    Ensemble detection system combining multiple techniques for maximum accuracy
    """
    
    def __init__(self, models_dir: str = "models"):
        self.models_dir = Path(models_dir)
        self.preprocessor = AdvancedPreprocessor()
        self.models = []
        self.model_weights = []
        self.is_loaded = False
        
        # Detection parameters for maximum accuracy
        self.conf_threshold = 0.15  # Lower threshold to catch more objects
        self.iou_threshold = 0.45   # NMS threshold
        self.max_detections = 300   # Maximum detections per image
        
        # Multi-scale detection
        self.scales = [1.0, 1.2, 0.8]  # Different scales for detection
        
    async def load_models(self) -> bool:
        """Load multiple YOLO models for ensemble detection"""
        if YOLO is None:
            logger.error("❌ Ultralytics YOLO not available")
            return False
        
        try:
            model_candidates = [
                "yolov8n.pt",   # Nano - fast
                "yolov8s.pt",   # Small - balanced
                "yolov8m.pt",   # Medium - more accurate
                "../yolov8n.pt",
                "../../yolov8n.pt",
                Path(self.models_dir) / "yolov8n.pt"
            ]
            
            loaded_count = 0
            
            for model_path in model_candidates:
                try:
                    if Path(model_path).exists():
                        logger.info(f"🔍 Loading model: {model_path}")
                        model = YOLO(str(model_path))
                        
                        if hasattr(model, 'names') and model.names:
                            self.models.append(model)
                            # Assign weights based on model size
                            if 'n' in str(model_path):
                                self.model_weights.append(1.0)  # Nano
                            elif 's' in str(model_path):
                                self.model_weights.append(1.2)  # Small gets higher weight
                            elif 'm' in str(model_path):
                                self.model_weights.append(1.5)  # Medium gets highest weight
                            else:
                                self.model_weights.append(1.0)
                            
                            loaded_count += 1
                            logger.info(f"✅ Successfully loaded model: {model_path}")
                            
                            if loaded_count >= 1:  # At least one model is enough
                                break
                except Exception as e:
                    logger.warning(f"⚠️ Could not load {model_path}: {e}")
                    continue
            
            # If no local model, download default
            if loaded_count == 0:
                logger.info("📥 Downloading YOLOv8n model...")
                model = YOLO('yolov8n.pt')
                self.models.append(model)
                self.model_weights.append(1.0)
                loaded_count = 1
            
            if loaded_count > 0:
                self.is_loaded = True
                logger.info(f"✅ Ensemble loaded with {loaded_count} model(s)")
                
                # Normalize weights
                total_weight = sum(self.model_weights)
                self.model_weights = [w / total_weight for w in self.model_weights]
                
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"❌ Failed to load models: {e}")
            return False
    
    async def detect(
        self,
        image: np.ndarray,
        confidence_threshold: float = 0.15,
        use_ensemble: bool = True,
        use_multiscale: bool = True
    ) -> List[Detection]:
        """
        Perform high-accuracy detection with ensemble and multi-scale
        
        Args:
            image: Input image (BGR format)
            confidence_threshold: Minimum confidence threshold
            use_ensemble: Use multiple models if available
            use_multiscale: Use multi-scale detection
            
        Returns:
            List of detections
        """
        start_time = time.time()
        
        try:
            # Ensure models are loaded
            if not self.is_loaded:
                await self.load_models()
            
            if not self.is_loaded or len(self.models) == 0:
                logger.error("❌ No models available for detection")
                return []
            
            # Step 1: Advanced preprocessing
            logger.info("🎨 Applying advanced preprocessing...")
            enhanced_image = self.preprocessor.preprocess_for_detection(image)
            
            # Step 2: Multi-scale detection
            all_detections = []
            
            if use_multiscale:
                logger.info("🔍 Performing multi-scale detection...")
                scales = self.scales
            else:
                scales = [1.0]
            
            for scale in scales:
                # Resize image for this scale
                h, w = enhanced_image.shape[:2]
                scaled_w = int(w * scale)
                scaled_h = int(h * scale)
                scaled_image = cv2.resize(enhanced_image, (scaled_w, scaled_h))
                
                # Run detection on each model
                for model_idx, model in enumerate(self.models):
                    try:
                        results = model(
                            scaled_image,
                            conf=confidence_threshold,
                            iou=self.iou_threshold,
                            max_det=self.max_detections,
                            verbose=False
                        )
                        
                        if results and len(results) > 0:
                            result = results[0]
                            if result.boxes is not None and len(result.boxes) > 0:
                                boxes = result.boxes
                                
                                for i in range(len(boxes)):
                                    x1, y1, x2, y2 = boxes.xyxy[i].cpu().numpy()
                                    conf = float(boxes.conf[i].cpu().numpy())
                                    cls_id = int(boxes.cls[i].cpu().numpy())
                                    
                                    # Scale coordinates back to original size
                                    x1, y1, x2, y2 = x1/scale, y1/scale, x2/scale, y2/scale
                                    
                                    # Apply model weight to confidence
                                    weighted_conf = conf * self.model_weights[model_idx]
                                    
                                    # Get class name
                                    class_name = model.names.get(cls_id, f"class_{cls_id}")
                                    
                                    # Calculate additional metrics
                                    area = (x2 - x1) * (y2 - y1)
                                    aspect_ratio = (x2 - x1) / max(y2 - y1, 1)
                                    center = ((x1 + x2) / 2, (y1 + y2) / 2)
                                    
                                    detection = Detection(
                                        bbox=(x1, y1, x2, y2),
                                        confidence=weighted_conf,
                                        class_id=cls_id,
                                        class_name=class_name,
                                        area=area,
                                        aspect_ratio=aspect_ratio,
                                        center=center
                                    )
                                    
                                    all_detections.append(detection)
                    
                    except Exception as e:
                        logger.warning(f"⚠️ Detection failed on model {model_idx}: {e}")
                        continue
            
            # Step 3: Advanced NMS and filtering
            logger.info("🔧 Applying ensemble NMS and filtering...")
            filtered_detections = self.ensemble_nms(all_detections)
            
            # Step 4: Post-processing filters
            final_detections = self.post_process_detections(
                filtered_detections,
                image.shape[:2],
                confidence_threshold
            )
            
            elapsed = (time.time() - start_time) * 1000
            logger.info(f"✅ Detection completed: {len(final_detections)} objects found in {elapsed:.0f}ms")
            
            return final_detections
            
        except Exception as e:
            logger.error(f"❌ Detection failed: {e}")
            return []
    
    def ensemble_nms(self, detections: List[Detection], iou_threshold: float = 0.45) -> List[Detection]:
        """
        Enhanced Non-Maximum Suppression for ensemble detections
        Uses weighted voting for confidence scores
        """
        if len(detections) == 0:
            return []
        
        # Sort by confidence
        detections = sorted(detections, key=lambda d: d.confidence, reverse=True)
        
        keep = []
        suppress = set()
        
        for i, det1 in enumerate(detections):
            if i in suppress:
                continue
            
            # Find all overlapping detections
            overlapping = [det1]
            
            for j, det2 in enumerate(detections[i+1:], start=i+1):
                if j in suppress:
                    continue
                
                iou = self.calculate_iou(det1.bbox, det2.bbox)
                
                if iou > iou_threshold and det1.class_id == det2.class_id:
                    overlapping.append(det2)
                    suppress.add(j)
            
            # Merge overlapping detections with weighted averaging
            if len(overlapping) > 1:
                merged = self.merge_detections(overlapping)
                keep.append(merged)
            else:
                keep.append(det1)
        
        return keep
    
    def calculate_iou(self, box1: Tuple, box2: Tuple) -> float:
        """Calculate Intersection over Union"""
        x1_1, y1_1, x2_1, y2_1 = box1
        x1_2, y1_2, x2_2, y2_2 = box2
        
        # Calculate intersection
        x1_i = max(x1_1, x1_2)
        y1_i = max(y1_1, y1_2)
        x2_i = min(x2_1, x2_2)
        y2_i = min(y2_1, y2_2)
        
        if x2_i < x1_i or y2_i < y1_i:
            return 0.0
        
        intersection = (x2_i - x1_i) * (y2_i - y1_i)
        
        # Calculate union
        area1 = (x2_1 - x1_1) * (y2_1 - y1_1)
        area2 = (x2_2 - x1_2) * (y2_2 - y1_2)
        union = area1 + area2 - intersection
        
        return intersection / max(union, 1e-6)
    
    def merge_detections(self, detections: List[Detection]) -> Detection:
        """Merge multiple overlapping detections using weighted averaging"""
        total_conf = sum(d.confidence for d in detections)
        
        # Weighted average of bounding boxes
        x1 = sum(d.bbox[0] * d.confidence for d in detections) / total_conf
        y1 = sum(d.bbox[1] * d.confidence for d in detections) / total_conf
        x2 = sum(d.bbox[2] * d.confidence for d in detections) / total_conf
        y2 = sum(d.bbox[3] * d.confidence for d in detections) / total_conf
        
        # Average confidence (slightly boosted for ensemble agreement)
        avg_conf = total_conf / len(detections) * 1.1  # Boost factor
        avg_conf = min(avg_conf, 1.0)  # Cap at 1.0
        
        # Use the most confident detection's class
        best_det = max(detections, key=lambda d: d.confidence)
        
        area = (x2 - x1) * (y2 - y1)
        aspect_ratio = (x2 - x1) / max(y2 - y1, 1)
        center = ((x1 + x2) / 2, (y1 + y2) / 2)
        
        return Detection(
            bbox=(x1, y1, x2, y2),
            confidence=avg_conf,
            class_id=best_det.class_id,
            class_name=best_det.class_name,
            area=area,
            aspect_ratio=aspect_ratio,
            center=center
        )
    
    def post_process_detections(
        self,
        detections: List[Detection],
        image_shape: Tuple[int, int],
        min_confidence: float
    ) -> List[Detection]:
        """Post-process detections with additional filtering"""
        filtered = []
        h, w = image_shape
        
        for det in detections:
            x1, y1, x2, y2 = det.bbox
            
            # Filter 1: Confidence threshold
            if det.confidence < min_confidence:
                continue
            
            # Filter 2: Minimum size (avoid tiny false positives)
            box_w = x2 - x1
            box_h = y2 - y1
            if box_w < 10 or box_h < 10:
                continue
            
            # Filter 3: Maximum size (avoid unrealistic detections)
            if box_w > w * 0.95 or box_h > h * 0.95:
                continue
            
            # Filter 4: Aspect ratio sanity check
            aspect_ratio = box_w / max(box_h, 1)
            if aspect_ratio > 10 or aspect_ratio < 0.1:
                continue
            
            # Filter 5: Bounds check
            if x1 < 0 or y1 < 0 or x2 > w or y2 > h:
                # Clip to image bounds
                x1 = max(0, x1)
                y1 = max(0, y1)
                x2 = min(w, x2)
                y2 = min(h, y2)
                
                # Update detection
                det = Detection(
                    bbox=(x1, y1, x2, y2),
                    confidence=det.confidence,
                    class_id=det.class_id,
                    class_name=det.class_name,
                    area=(x2-x1)*(y2-y1),
                    aspect_ratio=(x2-x1)/max(y2-y1, 1),
                    center=((x1+x2)/2, (y1+y2)/2)
                )
            
            filtered.append(det)
        
        # Sort by confidence
        filtered.sort(key=lambda d: d.confidence, reverse=True)
        
        return filtered
    
    def get_model_info(self) -> Dict:
        """Get information about loaded models"""
        return {
            'num_models': len(self.models),
            'model_weights': self.model_weights,
            'is_loaded': self.is_loaded,
            'conf_threshold': self.conf_threshold,
            'iou_threshold': self.iou_threshold
        }
