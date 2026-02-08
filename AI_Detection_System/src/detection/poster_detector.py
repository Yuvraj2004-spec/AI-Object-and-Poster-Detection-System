"""
🎨 Specialized Poster & Logo Detection Module
Advanced detection for marketing materials, brands, and advertisements
"""

import torch
import numpy as np
from typing import List, Dict, Any, Optional, Union
import cv2
from PIL import Image
import time
import logging
from .object_detector import YOLOv9ObjectDetector

logger = logging.getLogger(__name__)

class PosterDetector(YOLOv9ObjectDetector):
    """
    Specialized detector for posters, advertisements, and brand materials
    """
    
    def __init__(self, model_path: str = "yolov8n.pt", device: str = "auto"):
        super().__init__(model_path, device)
        
        # Poster-specific class mappings
        self.poster_classes = {
            'poster', 'advertisement', 'sign', 'banner', 'billboard',
            'logo', 'brand', 'label', 'sticker', 'flyer'
        }
        
        # Brand database for logo recognition
        self.brand_database = self._load_brand_database()
        
    def _load_brand_database(self) -> Dict[str, Dict]:
        """Load comprehensive brand recognition database"""
        return {
            # Technology Brands
            'apple': {
                'colors': ['white', 'black', 'silver'],
                'symbols': ['apple', 'bitten apple'],
                'keywords': ['iphone', 'ipad', 'mac', 'apple']
            },
            'google': {
                'colors': ['blue', 'red', 'yellow', 'green'],
                'symbols': ['G', 'colorful letters'],
                'keywords': ['google', 'search', 'android']
            },
            'microsoft': {
                'colors': ['blue', 'red', 'green', 'yellow'],
                'symbols': ['windows', 'four squares'],
                'keywords': ['windows', 'microsoft', 'office']
            },
            
            # Automotive Brands
            'bmw': {
                'colors': ['blue', 'white'],
                'symbols': ['roundel', 'circular logo', 'propeller'],
                'keywords': ['bmw', 'ultimate driving', 'sheer driving']
            },
            'mercedes': {
                'colors': ['silver', 'black'],
                'symbols': ['three-pointed star', 'star'],
                'keywords': ['mercedes', 'benz', 'the best']
            },
            'audi': {
                'colors': ['silver', 'black'],
                'symbols': ['four rings', 'circles'],
                'keywords': ['audi', 'quattro', 'vorsprung']
            },
            'tesla': {
                'colors': ['red', 'white', 'black'],
                'symbols': ['T', 'stylized T'],
                'keywords': ['tesla', 'electric', 'model s', 'model 3']
            },
            
            # Fashion & Lifestyle
            'nike': {
                'colors': ['black', 'white'],
                'symbols': ['swoosh', 'checkmark'],
                'keywords': ['nike', 'just do it', 'swoosh']
            },
            'adidas': {
                'colors': ['black', 'white'],
                'symbols': ['three stripes', 'trefoil'],
                'keywords': ['adidas', 'three stripes', 'impossible']
            },
            'coca-cola': {
                'colors': ['red', 'white'],
                'symbols': ['script logo', 'ribbon'],
                'keywords': ['coca cola', 'coke', 'taste the feeling']
            },
            
            # Food & Beverage
            'mcdonalds': {
                'colors': ['yellow', 'red'],
                'symbols': ['golden arches', 'M'],
                'keywords': ['mcdonalds', 'i\'m lovin it', 'golden arches']
            },
            'starbucks': {
                'colors': ['green', 'white'],
                'symbols': ['siren', 'mermaid', 'circular logo'],
                'keywords': ['starbucks', 'coffee', 'siren']
            }
        }
    
    def detect_posters(
        self,
        image: Union[np.ndarray, Image.Image, str],
        confidence_threshold: float = 0.3,
        enhance_poster_detection: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Detect posters and advertisements with enhanced analysis
        
        Args:
            image: Input image
            confidence_threshold: Lower threshold for poster detection
            enhance_poster_detection: Apply poster-specific enhancements
            
        Returns:
            List of enhanced poster detections
        """
        try:
            # Get base detections
            base_detections = self.detect_objects(
                image, 
                confidence_threshold=confidence_threshold
            )
            
            # Filter for poster-like objects
            poster_detections = []
            
            for detection in base_detections:
                class_name = detection["class_name"].lower()
                
                # Check if it's a poster-related class
                is_poster = (
                    any(poster_class in class_name for poster_class in self.poster_classes) or
                    self._has_poster_characteristics(detection, image)
                )
                
                if is_poster:
                    # Enhance with poster-specific analysis
                    enhanced_detection = self._enhance_poster_detection(detection, image)
                    poster_detections.append(enhanced_detection)
            
            logger.info(f"🎨 Found {len(poster_detections)} poster/advertisement objects")
            return poster_detections
            
        except Exception as e:
            logger.error(f"❌ Poster detection failed: {e}")
            return []
    
    def _has_poster_characteristics(self, detection: Dict, image: np.ndarray) -> bool:
        """
        Determine if detection has poster-like characteristics
        """
        try:
            bbox = detection["bbox"]
            
            # Extract region
            crop = self.extract_object_crop(image, bbox)
            
            # Poster characteristics
            aspect_ratio = bbox["width"] / bbox["height"]
            area_ratio = detection["area"] / (image.shape[0] * image.shape[1])
            
            # Posters are often:
            # 1. Rectangular (not square)
            # 2. Medium to large size
            # 3. Have text or structured content
            is_rectangular = 0.5 < aspect_ratio < 3.0
            is_significant_size = area_ratio > 0.05
            has_structure = self._analyze_structural_content(crop)
            
            return is_rectangular and (is_significant_size or has_structure)
            
        except Exception:
            return False
    
    def _enhance_poster_detection(self, detection: Dict, image: np.ndarray) -> Dict[str, Any]:
        """
        Enhance poster detection with brand recognition and content analysis
        """
        try:
            enhanced = detection.copy()
            
            # Extract poster crop
            crop = self.extract_object_crop(image, detection["bbox"])
            
            # Brand recognition
            brand_analysis = self._recognize_brand(crop)
            enhanced["brand_analysis"] = brand_analysis
            
            # Color analysis
            color_analysis = self._analyze_poster_colors(crop)
            enhanced["color_palette"] = color_analysis
            
            # Text regions (for OCR preparation)
            text_regions = self._identify_text_regions(crop)
            enhanced["text_regions"] = text_regions
            
            # Poster type classification
            poster_type = self._classify_poster_type(crop, brand_analysis)
            enhanced["poster_type"] = poster_type
            
            # Marketing category
            marketing_category = self._determine_marketing_category(brand_analysis, poster_type)
            enhanced["marketing_category"] = marketing_category
            
            return enhanced
            
        except Exception as e:
            logger.error(f"❌ Poster enhancement failed: {e}")
            return detection
    
    def _recognize_brand(self, crop: np.ndarray) -> Dict[str, Any]:
        """
        Recognize brand from poster crop using visual analysis
        """
        try:
            # Color-based brand matching
            dominant_colors = self._extract_dominant_colors(crop)
            
            brand_scores = {}
            
            for brand_name, brand_info in self.brand_database.items():
                score = 0
                
                # Color matching
                brand_colors = brand_info['colors']
                color_matches = sum(1 for color in dominant_colors if color in brand_colors)
                score += color_matches * 0.4
                
                # Simple shape/symbol detection would go here
                # For now using color-based heuristics
                
                if score > 0:
                    brand_scores[brand_name] = score
            
            # Get best match
            if brand_scores:
                best_brand = max(brand_scores.items(), key=lambda x: x[1])
                return {
                    "detected_brand": best_brand[0],
                    "confidence": min(best_brand[1], 1.0),
                    "all_matches": brand_scores
                }
            else:
                return {
                    "detected_brand": "unknown",
                    "confidence": 0.0,
                    "all_matches": {}
                }
                
        except Exception as e:
            logger.error(f"❌ Brand recognition failed: {e}")
            return {"detected_brand": "unknown", "confidence": 0.0}
    
    def _extract_dominant_colors(self, image: np.ndarray) -> List[str]:
        """Extract dominant colors and convert to color names"""
        try:
            # Resize for efficiency
            small = cv2.resize(image, (50, 50))
            
            # Convert to RGB
            rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
            
            # Flatten and get unique colors
            pixels = rgb.reshape(-1, 3)
            
            # Simple color classification
            colors = []
            for pixel in pixels[::10]:  # Sample every 10th pixel
                r, g, b = pixel
                color_name = self._rgb_to_color_name(r, g, b)
                if color_name not in colors:
                    colors.append(color_name)
                    
                if len(colors) >= 5:  # Limit to top 5 colors
                    break
            
            return colors
            
        except Exception:
            return ["unknown"]
    
    def _rgb_to_color_name(self, r: int, g: int, b: int) -> str:
        """Convert RGB values to approximate color names"""
        # Simple color classification
        if r > 200 and g > 200 and b > 200:
            return "white"
        elif r < 50 and g < 50 and b < 50:
            return "black"
        elif r > g + 50 and r > b + 50:
            return "red"
        elif g > r + 50 and g > b + 50:
            return "green"
        elif b > r + 50 and b > g + 50:
            return "blue"
        elif r > 150 and g > 150 and b < 100:
            return "yellow"
        elif r > 100 and g < 100 and b < 100:
            return "red"
        elif abs(r - g) < 30 and abs(g - b) < 30:
            if r > 128:
                return "gray"
            else:
                return "dark_gray"
        else:
            return "mixed"
    
    def _analyze_poster_colors(self, crop: np.ndarray) -> Dict[str, Any]:
        """Analyze color palette of poster"""
        try:
            dominant_colors = self._extract_dominant_colors(crop)
            
            # Calculate color distribution
            hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
            avg_hue = np.mean(hsv[:, :, 0])
            avg_saturation = np.mean(hsv[:, :, 1])
            avg_value = np.mean(hsv[:, :, 2])
            
            return {
                "dominant_colors": dominant_colors,
                "color_scheme": self._determine_color_scheme(dominant_colors),
                "brightness": avg_value / 255.0,
                "saturation": avg_saturation / 255.0,
                "warmth": "warm" if avg_hue < 30 or avg_hue > 150 else "cool"
            }
            
        except Exception:
            return {"dominant_colors": ["unknown"], "color_scheme": "unknown"}
    
    def _determine_color_scheme(self, colors: List[str]) -> str:
        """Determine color scheme type"""
        if len(colors) <= 2:
            return "minimal"
        elif "red" in colors and "white" in colors:
            return "classic"
        elif "blue" in colors and "white" in colors:
            return "corporate"
        elif "black" in colors and "white" in colors:
            return "monochrome"
        elif len(set(colors)) > 4:
            return "vibrant"
        else:
            return "balanced"
    
    def _identify_text_regions(self, crop: np.ndarray) -> List[Dict]:
        """Identify potential text regions for OCR"""
        try:
            gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
            
            # Text detection using edge analysis
            edges = cv2.Canny(gray, 50, 150)
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            text_regions = []
            
            for contour in contours:
                # Filter for text-like regions
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = w / h if h > 0 else 0
                area = w * h
                
                # Text characteristics: moderate aspect ratio, sufficient size
                if 0.1 < aspect_ratio < 10 and area > 100:
                    text_regions.append({
                        "bbox": {"x": x, "y": y, "width": w, "height": h},
                        "area": area,
                        "aspect_ratio": aspect_ratio
                    })
            
            return text_regions[:10]  # Limit to top 10 regions
            
        except Exception:
            return []
    
    def _classify_poster_type(self, crop: np.ndarray, brand_analysis: Dict) -> str:
        """Classify type of poster/advertisement"""
        try:
            # Basic classification based on brand and visual characteristics
            brand = brand_analysis.get("detected_brand", "unknown")
            
            if brand in ['nike', 'adidas']:
                return "sports_advertisement"
            elif brand in ['coca-cola', 'starbucks', 'mcdonalds']:
                return "food_beverage_ad"
            elif brand in ['apple', 'google', 'microsoft']:
                return "technology_ad"
            elif brand in ['bmw', 'mercedes', 'audi', 'tesla']:
                return "automotive_ad"
            else:
                # Fallback classification based on visual cues
                return "generic_advertisement"
                
        except Exception:
            return "unknown"
    
    def _determine_marketing_category(self, brand_analysis: Dict, poster_type: str) -> str:
        """Determine marketing category"""
        try:
            brand = brand_analysis.get("detected_brand", "unknown")
            
            # Marketing category mapping
            category_map = {
                "sports_advertisement": "Sports & Fitness",
                "food_beverage_ad": "Food & Beverage",
                "technology_ad": "Technology",
                "automotive_ad": "Automotive",
                "generic_advertisement": "General Marketing"
            }
            
            return category_map.get(poster_type, "Uncategorized")
            
        except Exception:
            return "Uncategorized"
    
    def _analyze_structural_content(self, crop: np.ndarray) -> bool:
        """Analyze if image has structured content like text or graphics"""
        try:
            gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
            
            # Edge density analysis
            edges = cv2.Canny(gray, 50, 150)
            edge_density = np.sum(edges > 0) / (edges.shape[0] * edges.shape[1])
            
            # Line detection
            lines = cv2.HoughLines(edges, 1, np.pi/180, threshold=30)
            has_lines = lines is not None and len(lines) > 5
            
            # Structural content if high edge density or clear lines
            return edge_density > 0.1 or has_lines
            
        except Exception:
            return False