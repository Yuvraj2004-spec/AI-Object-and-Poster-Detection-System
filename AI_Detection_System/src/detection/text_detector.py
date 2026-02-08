"""
📝 Text Detection Module - OCR Integration
Advanced text extraction using EasyOCR and PaddleOCR
"""

import numpy as np
from typing import List, Dict, Any, Optional, Union, Tuple
from PIL import Image
import cv2
import logging
import time

logger = logging.getLogger(__name__)

# Try to import OCR libraries
try:
    import easyocr
    EASYOCR_AVAILABLE = True
except ImportError:
    EASYOCR_AVAILABLE = False
    logger.warning("🔶 EasyOCR not available - install easyocr for text detection")

try:
    from paddleocr import PaddleOCR
    PADDLEOCR_AVAILABLE = True
except ImportError:
    PADDLEOCR_AVAILABLE = False
    logger.warning("🔶 PaddleOCR not available - install paddleocr for enhanced text detection")

class TextDetector:
    """
    Advanced text detection and OCR using multiple engines
    """
    
    def __init__(
        self, 
        ocr_engine: str = "auto",
        languages: List[str] = ["en"],
        gpu: bool = True
    ):
        """
        Initialize text detector
        
        Args:
            ocr_engine: OCR engine to use ("easyocr", "paddleocr", "auto")
            languages: Languages to detect
            gpu: Use GPU acceleration if available
        """
        self.languages = languages
        self.gpu = gpu
        self.ocr_engine = ocr_engine
        
        # Initialize OCR engines
        self.easyocr_reader = None
        self.paddleocr_reader = None
        
        self._initialize_engines()
    
    def _initialize_engines(self):
        """Initialize available OCR engines"""
        try:
            # Initialize EasyOCR
            if EASYOCR_AVAILABLE and self.ocr_engine in ["easyocr", "auto"]:
                try:
                    logger.info("🔄 Initializing EasyOCR...")
                    self.easyocr_reader = easyocr.Reader(
                        self.languages, 
                        gpu=self.gpu
                    )
                    logger.info("✅ EasyOCR initialized successfully")
                except Exception as e:
                    logger.warning(f"🔶 EasyOCR initialization failed: {e}")
            
            # Initialize PaddleOCR
            if PADDLEOCR_AVAILABLE and self.ocr_engine in ["paddleocr", "auto"]:
                try:
                    logger.info("🔄 Initializing PaddleOCR...")
                    self.paddleocr_reader = PaddleOCR(
                        use_angle_cls=True,
                        lang='en',  # Primary language
                        use_gpu=self.gpu
                    )
                    logger.info("✅ PaddleOCR initialized successfully")
                except Exception as e:
                    logger.warning(f"🔶 PaddleOCR initialization failed: {e}")
            
            # Check if any engine is available
            if not self.easyocr_reader and not self.paddleocr_reader:
                logger.warning("⚠️ No OCR engines available - text detection disabled")
            
        except Exception as e:
            logger.error(f"❌ OCR engine initialization failed: {e}")
    
    def extract_text(
        self, 
        image: Union[np.ndarray, Image.Image],
        confidence_threshold: float = 0.5,
        preprocess: bool = True
    ) -> Dict[str, Any]:
        """
        Extract text from image using available OCR engines
        
        Args:
            image: Input image
            confidence_threshold: Minimum confidence for text detection
            preprocess: Apply image preprocessing
            
        Returns:
            Text extraction results
        """
        try:
            start_time = time.time()
            
            # Prepare image
            processed_image = self._prepare_image_for_ocr(image, preprocess)
            
            # Try OCR engines in order of preference
            text_results = {"text": "", "confidence": 0.0, "details": [], "engine": "none"}
            
            # Try EasyOCR first
            if self.easyocr_reader:
                try:
                    easyocr_results = self._extract_with_easyocr(
                        processed_image, confidence_threshold
                    )
                    if easyocr_results["confidence"] > text_results["confidence"]:
                        text_results = easyocr_results
                except Exception as e:
                    logger.warning(f"⚠️ EasyOCR extraction failed: {e}")
            
            # Try PaddleOCR if no good results yet
            if (self.paddleocr_reader and 
                text_results["confidence"] < confidence_threshold):
                try:
                    paddleocr_results = self._extract_with_paddleocr(
                        processed_image, confidence_threshold
                    )
                    if paddleocr_results["confidence"] > text_results["confidence"]:
                        text_results = paddleocr_results
                except Exception as e:
                    logger.warning(f"⚠️ PaddleOCR extraction failed: {e}")
            
            # Add processing metadata
            processing_time = (time.time() - start_time) * 1000
            text_results["processing_time_ms"] = processing_time
            text_results["image_preprocessed"] = preprocess
            
            logger.info(
                f"📝 Text extraction completed in {processing_time:.1f}ms "
                f"(engine: {text_results['engine']})"
            )
            
            return text_results
            
        except Exception as e:
            logger.error(f"❌ Text extraction failed: {e}")
            return {
                "text": "",
                "confidence": 0.0,
                "details": [],
                "engine": "error",
                "error": str(e)
            }
    
    def _prepare_image_for_ocr(
        self, 
        image: Union[np.ndarray, Image.Image], 
        preprocess: bool
    ) -> np.ndarray:
        """Prepare image for OCR processing"""
        try:
            # Convert to numpy array
            if isinstance(image, Image.Image):
                img_array = np.array(image)
            else:
                img_array = image.copy()
            
            # Ensure BGR format for OpenCV
            if len(img_array.shape) == 3 and img_array.shape[2] == 3:
                # Assume RGB, convert to BGR for OpenCV
                img_array = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
            
            if not preprocess:
                return img_array
            
            # Apply preprocessing for better OCR
            processed = img_array.copy()
            
            # Convert to grayscale
            if len(processed.shape) == 3:
                gray = cv2.cvtColor(processed, cv2.COLOR_BGR2GRAY)
            else:
                gray = processed
            
            # Apply image enhancements
            # 1. Noise reduction
            denoised = cv2.medianBlur(gray, 3)
            
            # 2. Contrast enhancement
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
            enhanced = clahe.apply(denoised)
            
            # 3. Threshold for better text visibility
            _, binary = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Convert back to BGR for consistency
            processed = cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR)
            
            return processed
            
        except Exception as e:
            logger.warning(f"⚠️ Image preprocessing failed: {e}")
            # Return original image if preprocessing fails
            if isinstance(image, Image.Image):
                return np.array(image)
            return image
    
    def _extract_with_easyocr(
        self, 
        image: np.ndarray, 
        confidence_threshold: float
    ) -> Dict[str, Any]:
        """Extract text using EasyOCR"""
        try:
            # Run EasyOCR
            results = self.easyocr_reader.readtext(image)
            
            # Process results
            all_text = []
            text_details = []
            confidences = []
            
            for (bbox, text, confidence) in results:
                if confidence >= confidence_threshold:
                    all_text.append(text)
                    confidences.append(confidence)
                    
                    # Convert bbox format
                    x_coords = [point[0] for point in bbox]
                    y_coords = [point[1] for point in bbox]
                    
                    text_details.append({
                        "text": text,
                        "confidence": confidence,
                        "bbox": {
                            "x1": min(x_coords),
                            "y1": min(y_coords),
                            "x2": max(x_coords),
                            "y2": max(y_coords)
                        }
                    })
            
            # Combine results
            combined_text = " ".join(all_text)
            avg_confidence = np.mean(confidences) if confidences else 0.0
            
            return {
                "text": combined_text,
                "confidence": avg_confidence,
                "details": text_details,
                "engine": "easyocr",
                "word_count": len(all_text)
            }
            
        except Exception as e:
            logger.error(f"❌ EasyOCR extraction failed: {e}")
            return {"text": "", "confidence": 0.0, "details": [], "engine": "easyocr_error"}
    
    def _extract_with_paddleocr(
        self, 
        image: np.ndarray, 
        confidence_threshold: float
    ) -> Dict[str, Any]:
        """Extract text using PaddleOCR"""
        try:
            # Run PaddleOCR
            results = self.paddleocr_reader.ocr(image, cls=True)
            
            # Process results
            all_text = []
            text_details = []
            confidences = []
            
            if results and results[0]:
                for line in results[0]:
                    if len(line) >= 2:
                        bbox, (text, confidence) = line[0], line[1]
                        
                        if confidence >= confidence_threshold:
                            all_text.append(text)
                            confidences.append(confidence)
                            
                            # Convert bbox format
                            x_coords = [point[0] for point in bbox]
                            y_coords = [point[1] for point in bbox]
                            
                            text_details.append({
                                "text": text,
                                "confidence": confidence,
                                "bbox": {
                                    "x1": min(x_coords),
                                    "y1": min(y_coords),
                                    "x2": max(x_coords),
                                    "y2": max(y_coords)
                                }
                            })
            
            # Combine results
            combined_text = " ".join(all_text)
            avg_confidence = np.mean(confidences) if confidences else 0.0
            
            return {
                "text": combined_text,
                "confidence": avg_confidence,
                "details": text_details,
                "engine": "paddleocr",
                "word_count": len(all_text)
            }
            
        except Exception as e:
            logger.error(f"❌ PaddleOCR extraction failed: {e}")
            return {"text": "", "confidence": 0.0, "details": [], "engine": "paddleocr_error"}
    
    def detect_text_regions(
        self, 
        image: Union[np.ndarray, Image.Image]
    ) -> List[Dict[str, Any]]:
        """
        Detect text regions without full OCR
        Useful for preprocessing and region identification
        """
        try:
            # Prepare image
            if isinstance(image, Image.Image):
                img_array = np.array(image)
            else:
                img_array = image.copy()
            
            # Convert to grayscale
            if len(img_array.shape) == 3:
                gray = cv2.cvtColor(img_array, cv2.COLOR_BGR2GRAY)
            else:
                gray = img_array
            
            # Text region detection using MSER (Maximally Stable Extremal Regions)
            mser = cv2.MSER_create()
            regions, _ = mser.detectRegions(gray)
            
            text_regions = []
            
            for region in regions:
                # Get bounding box of region
                x, y, w, h = cv2.boundingRect(region.reshape(-1, 1, 2))
                
                # Filter regions by size and aspect ratio (typical for text)
                aspect_ratio = w / h if h > 0 else 0
                area = w * h
                
                if (area > 100 and  # Minimum area
                    0.1 < aspect_ratio < 10 and  # Reasonable aspect ratio
                    w > 10 and h > 5):  # Minimum dimensions
                    
                    text_regions.append({
                        "bbox": {"x": x, "y": y, "width": w, "height": h},
                        "area": area,
                        "aspect_ratio": aspect_ratio,
                        "confidence": 0.7  # Default confidence for region detection
                    })
            
            # Sort by area (larger regions first)
            text_regions.sort(key=lambda x: x["area"], reverse=True)
            
            return text_regions[:20]  # Return top 20 regions
            
        except Exception as e:
            logger.error(f"❌ Text region detection failed: {e}")
            return []
    
    def is_text_heavy_image(
        self, 
        image: Union[np.ndarray, Image.Image],
        text_area_threshold: float = 0.1
    ) -> bool:
        """
        Determine if image contains significant amount of text
        
        Args:
            image: Input image
            text_area_threshold: Minimum ratio of text area to total area
            
        Returns:
            True if image is text-heavy
        """
        try:
            # Detect text regions
            text_regions = self.detect_text_regions(image)
            
            if not text_regions:
                return False
            
            # Calculate total text area
            if isinstance(image, Image.Image):
                img_array = np.array(image)
            else:
                img_array = image
            
            total_image_area = img_array.shape[0] * img_array.shape[1]
            total_text_area = sum(region["area"] for region in text_regions)
            
            text_ratio = total_text_area / total_image_area
            
            return text_ratio > text_area_threshold
            
        except Exception as e:
            logger.error(f"❌ Text density analysis failed: {e}")
            return False
    
    def get_engine_status(self) -> Dict[str, Any]:
        """Get status of OCR engines"""
        return {
            "easyocr": {
                "available": EASYOCR_AVAILABLE,
                "initialized": self.easyocr_reader is not None,
                "languages": self.languages if self.easyocr_reader else []
            },
            "paddleocr": {
                "available": PADDLEOCR_AVAILABLE,
                "initialized": self.paddleocr_reader is not None,
                "gpu_enabled": self.gpu
            },
            "active_engine": (
                "easyocr" if self.easyocr_reader else
                "paddleocr" if self.paddleocr_reader else
                "none"
            )
        }