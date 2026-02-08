"""
🔗 Universal Detection Engine - Multi-Modal AI Fusion
Combines YOLO, CLIP, BLIP2, and OCR for Claude-level detection accuracy
"""

import asyncio
import time
import numpy as np
from typing import List, Dict, Any, Union, Optional
from PIL import Image
import cv2
import logging
from concurrent.futures import ThreadPoolExecutor

# Import detection modules
from .object_detector import YOLOv9ObjectDetector
from .poster_detector import PosterDetector
from .semantic_engine import SemanticAnalyzer
from .text_detector import TextDetector

logger = logging.getLogger(__name__)

class UniversalDetectionEngine:
    """
    🌟 Universal Detection Engine
    
    Multi-modal AI system combining:
    - YOLO object detection
    - Specialized poster/brand detection  
    - CLIP/BLIP2 semantic analysis
    - OCR text extraction
    - Intelligent result fusion
    """
    
    def __init__(
        self,
        device: str = "auto",
        enable_semantic: bool = True,
        enable_ocr: bool = True,
        parallel_processing: bool = True,
        confidence_threshold: float = 0.5
    ):
        """
        Initialize Universal Detection Engine
        
        Args:
            device: Compute device ("auto", "cuda", "cpu")
            enable_semantic: Enable CLIP/BLIP2 semantic analysis
            enable_ocr: Enable OCR text detection
            parallel_processing: Enable parallel processing
            confidence_threshold: Default confidence threshold
        """
        self.device = device
        self.enable_semantic = enable_semantic
        self.enable_ocr = enable_ocr
        self.parallel_processing = parallel_processing
        self.default_confidence = confidence_threshold
        
        # Performance tracking
        self.performance_stats = {
            "total_detections": 0,
            "avg_processing_time": 0.0,
            "success_rate": 0.0
        }
        
        # Initialize detection modules
        self._initialize_modules()
    
    def _initialize_modules(self):
        """Initialize all detection modules"""
        try:
            logger.info("🔄 Initializing Universal Detection Engine...")
            
            # Core object detector (required)
            logger.info("📦 Loading YOLO object detector...")
            self.object_detector = YOLOv9ObjectDetector(device=self.device)
            
            # Poster detector (required)
            logger.info("🎨 Loading poster detector...")
            self.poster_detector = PosterDetector(device=self.device)
            
            # Semantic analyzer (optional)
            self.semantic_analyzer = None
            if self.enable_semantic:
                try:
                    logger.info("🧠 Loading semantic analyzer...")
                    self.semantic_analyzer = SemanticAnalyzer(device=self.device)
                    logger.info("✅ Semantic analyzer loaded")
                except Exception as e:
                    logger.warning(f"⚠️ Semantic analyzer failed to load: {e}")
                    self.enable_semantic = False
            
            # Text detector (optional)
            self.text_detector = None
            if self.enable_ocr:
                try:
                    logger.info("📝 Loading text detector...")
                    self.text_detector = TextDetector()
                    logger.info("✅ Text detector loaded")
                except Exception as e:
                    logger.warning(f"⚠️ Text detector failed to load: {e}")
                    self.enable_ocr = False
            
            logger.info("🌟 Universal Detection Engine ready!")
            
        except Exception as e:
            logger.error(f"❌ Engine initialization failed: {e}")
            raise
    
    async def process_image(
        self,
        image: Union[np.ndarray, Image.Image, str],
        confidence_threshold: float = 0.5,
        enable_enhancement: bool = True,
        return_crops: bool = False
    ) -> Dict[str, Any]:
        """
        🎯 MAIN PROCESSING PIPELINE
        Process image through complete detection pipeline
        
        Args:
            image: Input image
            confidence_threshold: Detection confidence threshold
            enable_enhancement: Enable semantic enhancement
            return_crops: Return cropped object images
            
        Returns:
            Comprehensive detection results
        """
        try:
            start_time = time.time()
            
            # Prepare image
            processed_image = self._prepare_image(image)
            
            # PHASE 1: Core Object Detection
            logger.info("🔍 Phase 1: Object Detection")
            base_detections = await self._run_object_detection(
                processed_image, confidence_threshold
            )
            
            # PHASE 2: Specialized Detection (Posters, etc.)
            logger.info("🎨 Phase 2: Specialized Detection")
            specialized_detections = await self._run_specialized_detection(
                processed_image, confidence_threshold
            )
            
            # PHASE 3: Semantic Enhancement (if enabled)
            enhanced_detections = base_detections.copy()
            if enable_enhancement and self.enable_semantic:
                logger.info("🧠 Phase 3: Semantic Enhancement")
                enhanced_detections = await self._enhance_with_semantics(
                    processed_image, enhanced_detections
                )
            
            # PHASE 4: Text Detection (if enabled)
            if self.enable_ocr:
                logger.info("📝 Phase 4: Text Detection")
                enhanced_detections = await self._add_text_analysis(
                    processed_image, enhanced_detections
                )
            
            # PHASE 5: Fusion & Final Processing
            logger.info("🧩 Phase 5: Final Fusion")
            final_results = await self._fuse_all_results(
                processed_image,
                enhanced_detections,
                specialized_detections,
                return_crops
            )
            
            # Performance tracking
            total_time = (time.time() - start_time) * 1000
            self._update_performance_stats(total_time, True)
            
            # Add metadata
            final_results.update({
                "processing_time_ms": total_time,
                "timestamp": time.time(),
                "engine_version": "1.0.0",
                "modules_used": self._get_active_modules(),
                "performance_stats": self.performance_stats.copy()
            })
            
            logger.info(f"🎉 Processing complete in {total_time:.1f}ms")
            return final_results
            
        except Exception as e:
            logger.error(f"❌ Processing failed: {e}")
            self._update_performance_stats(0, False)
            return {
                "error": str(e),
                "detections": [],
                "processing_time_ms": 0
            }
    
    def _prepare_image(self, image: Union[np.ndarray, Image.Image, str]) -> np.ndarray:
        """Prepare image for processing"""
        try:
            if isinstance(image, str):
                # Load from path
                pil_image = Image.open(image)
                return np.array(pil_image)
            elif isinstance(image, Image.Image):
                return np.array(image)
            elif isinstance(image, np.ndarray):
                return image
            else:
                raise ValueError(f"Unsupported image type: {type(image)}")
                
        except Exception as e:
            logger.error(f"❌ Image preparation failed: {e}")
            raise
    
    async def _run_object_detection(
        self, 
        image: np.ndarray, 
        confidence_threshold: float
    ) -> List[Dict[str, Any]]:
        """Run core object detection"""
        try:
            if self.parallel_processing:
                # Run in thread pool for non-blocking execution
                loop = asyncio.get_event_loop()
                with ThreadPoolExecutor() as executor:
                    detections = await loop.run_in_executor(
                        executor,
                        self.object_detector.detect_objects,
                        image,
                        confidence_threshold
                    )
            else:
                detections = self.object_detector.detect_objects(
                    image, confidence_threshold
                )
            
            logger.info(f"🎯 Found {len(detections)} base objects")
            return detections
            
        except Exception as e:
            logger.error(f"❌ Object detection failed: {e}")
            return []
    
    async def _run_specialized_detection(
        self, 
        image: np.ndarray, 
        confidence_threshold: float
    ) -> Dict[str, List[Dict]]:
        """Run specialized detections (posters, etc.)"""
        try:
            specialized_results = {}
            
            # Poster detection
            if self.parallel_processing:
                loop = asyncio.get_event_loop()
                with ThreadPoolExecutor() as executor:
                    poster_detections = await loop.run_in_executor(
                        executor,
                        self.poster_detector.detect_posters,
                        image,
                        confidence_threshold * 0.7  # Lower threshold for posters
                    )
            else:
                poster_detections = self.poster_detector.detect_posters(
                    image, confidence_threshold * 0.7
                )
            
            specialized_results["posters"] = poster_detections
            logger.info(f"🎨 Found {len(poster_detections)} posters/ads")
            
            return specialized_results
            
        except Exception as e:
            logger.error(f"❌ Specialized detection failed: {e}")
            return {}
    
    async def _enhance_with_semantics(
        self, 
        image: np.ndarray, 
        detections: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Enhance detections with semantic analysis"""
        try:
            if not self.semantic_analyzer:
                return detections
            
            enhanced_detections = []
            
            for detection in detections:
                try:
                    # Get semantic analysis for this detection
                    bbox = detection["bbox"]
                    
                    if self.parallel_processing:
                        loop = asyncio.get_event_loop()
                        with ThreadPoolExecutor() as executor:
                            semantic_analysis = await loop.run_in_executor(
                                executor,
                                self.semantic_analyzer.analyze_image_semantics,
                                image,
                                bbox
                            )
                    else:
                        semantic_analysis = self.semantic_analyzer.analyze_image_semantics(
                            image, bbox
                        )
                    
                    # Enhance detection with semantic information
                    enhanced_detection = detection.copy()
                    enhanced_detection["semantic_analysis"] = semantic_analysis
                    
                    # Generate intelligent description
                    description = self.semantic_analyzer.describe_object(
                        image, bbox, detection["class_name"]
                    )
                    enhanced_detection["intelligent_description"] = description
                    
                    # Update classification if semantic analysis suggests better match
                    self._apply_semantic_corrections(enhanced_detection, semantic_analysis)
                    
                    enhanced_detections.append(enhanced_detection)
                    
                except Exception as e:
                    logger.warning(f"⚠️ Semantic enhancement failed for detection: {e}")
                    enhanced_detections.append(detection)
            
            logger.info(f"🧠 Enhanced {len(enhanced_detections)} detections with semantics")
            return enhanced_detections
            
        except Exception as e:
            logger.error(f"❌ Semantic enhancement failed: {e}")
            return detections
    
    def _apply_semantic_corrections(
        self, 
        detection: Dict[str, Any], 
        semantic_analysis: Dict[str, Any]
    ):
        """Apply semantic corrections to improve classification"""
        try:
            original_class = detection["class_name"]
            original_confidence = detection["confidence"]
            
            # Get classification results from semantic analysis
            classification = semantic_analysis.get("classification", {})
            
            # Check if semantic analysis suggests a better classification
            best_semantic_match = None
            best_semantic_confidence = 0.0
            
            for category, results in classification.items():
                if results and results[0]["confidence"] > best_semantic_confidence:
                    best_semantic_match = results[0]
                    best_semantic_confidence = results[0]["confidence"]
            
            # Apply correction if semantic analysis is more confident
            if (best_semantic_match and 
                best_semantic_confidence > original_confidence + 0.2):
                
                detection["original_class"] = original_class
                detection["original_confidence"] = original_confidence
                detection["class_name"] = best_semantic_match["label"]
                detection["confidence"] = min(best_semantic_confidence, 0.95)
                detection["correction_applied"] = True
                detection["correction_reason"] = "semantic_analysis_override"
                
                logger.info(
                    f"🔄 Corrected {original_class} → {best_semantic_match['label']} "
                    f"(confidence: {best_semantic_confidence:.2f})"
                )
            
        except Exception as e:
            logger.warning(f"⚠️ Semantic correction failed: {e}")
    
    async def _add_text_analysis(
        self, 
        image: np.ndarray, 
        detections: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Add OCR text analysis to detections"""
        try:
            if not self.text_detector:
                return detections
            
            enhanced_detections = []
            
            for detection in detections:
                enhanced_detection = detection.copy()
                
                # Extract text from object region
                bbox = detection["bbox"]
                crop = self.object_detector.extract_object_crop(image, bbox)
                
                if self.parallel_processing:
                    loop = asyncio.get_event_loop()
                    with ThreadPoolExecutor() as executor:
                        text_results = await loop.run_in_executor(
                            executor,
                            self.text_detector.extract_text,
                            crop
                        )
                else:
                    text_results = self.text_detector.extract_text(crop)
                
                enhanced_detection["text_analysis"] = text_results
                enhanced_detections.append(enhanced_detection)
            
            logger.info(f"📝 Added text analysis to {len(enhanced_detections)} detections")
            return enhanced_detections
            
        except Exception as e:
            logger.error(f"❌ Text analysis failed: {e}")
            return detections
    
    async def _fuse_all_results(
        self,
        image: np.ndarray,
        object_detections: List[Dict[str, Any]],
        specialized_detections: Dict[str, List[Dict]],
        return_crops: bool
    ) -> Dict[str, Any]:
        """Fuse all detection results into final output"""
        try:
            # Combine all detections
            all_detections = object_detections.copy()
            
            # Add specialized detections
            for detection_type, detections in specialized_detections.items():
                for detection in detections:
                    detection["detection_type"] = detection_type
                    all_detections.append(detection)
            
            # Remove duplicates (same object detected by multiple methods)
            unique_detections = self._remove_duplicate_detections(all_detections)
            
            # Sort by confidence
            unique_detections.sort(key=lambda x: x["confidence"], reverse=True)
            
            # Generate final results structure
            results = {
                "detections": unique_detections,
                "summary": {
                    "total_objects": len(unique_detections),
                    "object_types": list(set(d["class_name"] for d in unique_detections)),
                    "avg_confidence": np.mean([d["confidence"] for d in unique_detections]) if unique_detections else 0.0,
                    "has_text": any("text_analysis" in d and d["text_analysis"].get("text") for d in unique_detections),
                    "has_brands": any("brand_analysis" in d for d in unique_detections)
                },
                "image_info": {
                    "width": image.shape[1],
                    "height": image.shape[0],
                    "channels": image.shape[2] if len(image.shape) > 2 else 1
                }
            }
            
            # Add crops if requested
            if return_crops:
                results["crops"] = self._extract_all_crops(image, unique_detections)
            
            return results
            
        except Exception as e:
            logger.error(f"❌ Result fusion failed: {e}")
            return {
                "detections": object_detections,
                "summary": {"total_objects": len(object_detections)},
                "error": str(e)
            }
    
    def _remove_duplicate_detections(
        self, 
        detections: List[Dict[str, Any]], 
        iou_threshold: float = 0.5
    ) -> List[Dict[str, Any]]:
        """Remove duplicate detections using IoU threshold"""
        try:
            if len(detections) <= 1:
                return detections
            
            # Sort by confidence (descending)
            detections.sort(key=lambda x: x["confidence"], reverse=True)
            
            unique_detections = []
            
            for detection in detections:
                is_duplicate = False
                
                for existing in unique_detections:
                    iou = self._calculate_iou(detection["bbox"], existing["bbox"])
                    if iou > iou_threshold:
                        is_duplicate = True
                        break
                
                if not is_duplicate:
                    unique_detections.append(detection)
            
            logger.info(f"🔄 Removed {len(detections) - len(unique_detections)} duplicate detections")
            return unique_detections
            
        except Exception as e:
            logger.warning(f"⚠️ Duplicate removal failed: {e}")
            return detections
    
    def _calculate_iou(self, bbox1: Dict[str, float], bbox2: Dict[str, float]) -> float:
        """Calculate Intersection over Union of two bounding boxes"""
        try:
            # Calculate intersection
            x1 = max(bbox1["x1"], bbox2["x1"])
            y1 = max(bbox1["y1"], bbox2["y1"])
            x2 = min(bbox1["x2"], bbox2["x2"])
            y2 = min(bbox1["y2"], bbox2["y2"])
            
            if x2 <= x1 or y2 <= y1:
                return 0.0
            
            intersection = (x2 - x1) * (y2 - y1)
            
            # Calculate union
            area1 = (bbox1["x2"] - bbox1["x1"]) * (bbox1["y2"] - bbox1["y1"])
            area2 = (bbox2["x2"] - bbox2["x1"]) * (bbox2["y2"] - bbox2["y1"])
            
            union = area1 + area2 - intersection
            
            return intersection / union if union > 0 else 0.0
            
        except Exception:
            return 0.0
    
    def _extract_all_crops(
        self, 
        image: np.ndarray, 
        detections: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Extract crops for all detections"""
        try:
            crops = []
            
            for i, detection in enumerate(detections):
                crop = self.object_detector.extract_object_crop(image, detection["bbox"])
                
                # Convert to base64 for JSON serialization
                _, buffer = cv2.imencode('.jpg', crop)
                import base64
                crop_b64 = base64.b64encode(buffer).decode('utf-8')
                
                crops.append({
                    "detection_id": i,
                    "class_name": detection["class_name"],
                    "crop_base64": crop_b64,
                    "crop_size": {
                        "width": crop.shape[1],
                        "height": crop.shape[0]
                    }
                })
            
            return crops
            
        except Exception as e:
            logger.error(f"❌ Crop extraction failed: {e}")
            return []
    
    def _get_active_modules(self) -> List[str]:
        """Get list of active modules"""
        modules = ["object_detector", "poster_detector"]
        
        if self.semantic_analyzer:
            modules.append("semantic_analyzer")
        if self.text_detector:
            modules.append("text_detector")
            
        return modules
    
    def _update_performance_stats(self, processing_time: float, success: bool):
        """Update performance statistics"""
        self.performance_stats["total_detections"] += 1
        
        # Update average processing time
        current_avg = self.performance_stats["avg_processing_time"]
        total = self.performance_stats["total_detections"]
        
        self.performance_stats["avg_processing_time"] = (
            (current_avg * (total - 1) + processing_time) / total
        )
        
        # Update success rate
        if success:
            current_success_rate = self.performance_stats["success_rate"]
            self.performance_stats["success_rate"] = (
                (current_success_rate * (total - 1) + 1.0) / total
            )
        else:
            current_success_rate = self.performance_stats["success_rate"]
            self.performance_stats["success_rate"] = (
                (current_success_rate * (total - 1) + 0.0) / total
            )
    
    def get_performance_report(self) -> Dict[str, Any]:
        """Get detailed performance report"""
        return {
            "engine_stats": self.performance_stats.copy(),
            "module_status": {
                "object_detector": "active",
                "poster_detector": "active",
                "semantic_analyzer": "active" if self.semantic_analyzer else "disabled",
                "text_detector": "active" if self.text_detector else "disabled"
            },
            "device": self.device,
            "parallel_processing": self.parallel_processing
        }