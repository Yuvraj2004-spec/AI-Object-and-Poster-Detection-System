"""
🧠 Semantic Analysis Engine - CLIP/BLIP2 Integration
Advanced semantic understanding for Claude-level object recognition
"""

import numpy as np
from typing import List, Dict, Any, Optional, Union, Tuple
from PIL import Image
import cv2
import logging
import time

logger = logging.getLogger(__name__)

# Try to import CLIP and BLIP2 models
try:
    import clip
    import torch
    CLIP_AVAILABLE = True
except ImportError:
    CLIP_AVAILABLE = False
    logger.warning("🔶 CLIP not available - install clip-by-openai for semantic analysis")

try:
    from transformers import BlipProcessor, BlipForConditionalGeneration
    BLIP_AVAILABLE = True
except ImportError:
    BLIP_AVAILABLE = False
    logger.warning("🔶 BLIP2 not available - install transformers for image captioning")

class SemanticAnalyzer:
    """
    Advanced semantic analysis using CLIP and BLIP2
    Provides Claude-level understanding of image content
    """
    
    def __init__(self, device: str = "auto"):
        """
        Initialize semantic analyzer
        
        Args:
            device: Compute device ("auto", "cuda", "cpu")
        """
        self.device = self._get_device(device)
        
        # Model instances
        self.clip_model = None
        self.clip_preprocess = None
        self.blip_processor = None
        self.blip_model = None
        
        # Classification categories
        self.classification_categories = {
            "vehicles": [
                "car", "truck", "motorcycle", "bicycle", "bus", "van", "SUV",
                "sports car", "supercar", "McLaren", "Ferrari", "Lamborghini",
                "BMW", "Mercedes", "Audi", "Tesla", "sedan", "coupe", "convertible"
            ],
            "animals": [
                "dog", "cat", "bird", "horse", "cow", "sheep", "elephant",
                "lion", "tiger", "bear", "deer", "rabbit", "fish", "dolphin"
            ],
            "food": [
                "pizza", "burger", "sandwich", "apple", "banana", "orange",
                "bread", "cake", "cookie", "coffee", "tea", "wine", "beer"
            ],
            "people": [
                "person", "man", "woman", "child", "baby", "adult", "elderly",
                "athlete", "doctor", "teacher", "worker", "student"
            ],
            "objects": [
                "chair", "table", "book", "phone", "laptop", "TV", "bottle",
                "cup", "plate", "clock", "lamp", "bag", "shoe", "hat"
            ],
            "nature": [
                "tree", "flower", "grass", "mountain", "ocean", "river", "sky",
                "cloud", "sun", "moon", "star", "rock", "leaf", "branch"
            ],
            "architecture": [
                "building", "house", "bridge", "tower", "church", "castle",
                "monument", "skyscraper", "stadium", "airport", "station"
            ]
        }
        
        # Initialize models
        self._initialize_models()
    
    def _get_device(self, device: str) -> str:
        """Determine optimal device"""
        if device == "auto":
            if CLIP_AVAILABLE and torch.cuda.is_available():
                return "cuda"
            else:
                return "cpu"
        return device
    
    def _initialize_models(self):
        """Initialize CLIP and BLIP2 models"""
        try:
            # Initialize CLIP
            if CLIP_AVAILABLE:
                try:
                    logger.info("🔄 Loading CLIP model...")
                    self.clip_model, self.clip_preprocess = clip.load(
                        "ViT-B/32", device=self.device
                    )
                    logger.info("✅ CLIP model loaded successfully")
                except Exception as e:
                    logger.warning(f"⚠️ CLIP model failed to load: {e}")
            
            # Initialize BLIP2
            if BLIP_AVAILABLE:
                try:
                    logger.info("🔄 Loading BLIP2 model...")
                    self.blip_processor = BlipProcessor.from_pretrained(
                        "Salesforce/blip-image-captioning-base"
                    )
                    self.blip_model = BlipForConditionalGeneration.from_pretrained(
                        "Salesforce/blip-image-captioning-base"
                    )
                    
                    # Move to device if CUDA available
                    if self.device == "cuda":
                        self.blip_model = self.blip_model.to(self.device)
                    
                    logger.info("✅ BLIP2 model loaded successfully")
                except Exception as e:
                    logger.warning(f"⚠️ BLIP2 model failed to load: {e}")
            
            # Log initialization status
            if not self.clip_model and not self.blip_model:
                logger.warning("⚠️ No semantic models available - analysis will be limited")
            
        except Exception as e:
            logger.error(f"❌ Semantic model initialization failed: {e}")
    
    def analyze_image_semantics(
        self, 
        image: Union[np.ndarray, Image.Image],
        bbox: Optional[Dict[str, float]] = None
    ) -> Dict[str, Any]:
        """
        Comprehensive semantic analysis of image or image region
        
        Args:
            image: Input image
            bbox: Optional bounding box to analyze specific region
            
        Returns:
            Semantic analysis results
        """
        try:
            start_time = time.time()
            
            # Prepare image
            if isinstance(image, np.ndarray):
                # Convert BGR to RGB if needed
                if image.shape[2] == 3:
                    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                pil_image = Image.fromarray(image)
            else:
                pil_image = image
            
            # Extract region if bbox provided
            if bbox:
                x1, y1 = int(bbox["x1"]), int(bbox["y1"])
                x2, y2 = int(bbox["x2"]), int(bbox["y2"])
                pil_image = pil_image.crop((x1, y1, x2, y2))
            
            # Run semantic analysis
            results = {
                "timestamp": time.time(),
                "has_bbox": bbox is not None,
                "image_size": pil_image.size
            }
            
            # CLIP classification
            if self.clip_model:
                clip_results = self._run_clip_analysis(pil_image)
                results["classification"] = clip_results
                results["clip_available"] = True
            else:
                results["classification"] = {}
                results["clip_available"] = False
            
            # BLIP2 captioning
            if self.blip_model:
                caption = self._run_blip_captioning(pil_image)
                results["caption"] = caption
                results["blip_available"] = True
            else:
                results["caption"] = ""
                results["blip_available"] = False
            
            # Calculate overall confidence
            results["confidence"] = self._calculate_semantic_confidence(results)
            
            # Processing time
            processing_time = (time.time() - start_time) * 1000
            results["processing_time_ms"] = processing_time
            
            return results
            
        except Exception as e:
            logger.error(f"❌ Semantic analysis failed: {e}")
            return {
                "error": str(e),
                "confidence": 0.0,
                "classification": {},
                "caption": "",
                "clip_available": False,
                "blip_available": False
            }
    
    def _run_clip_analysis(self, image: Image.Image) -> Dict[str, List[Dict]]:
        """Run CLIP zero-shot classification"""
        try:
            # Prepare image
            image_tensor = self.clip_preprocess(image).unsqueeze(0).to(self.device)
            
            # Run classification for each category
            classification_results = {}
            
            for category, labels in self.classification_categories.items():
                # Create text prompts
                text_prompts = [f"a photo of a {label}" for label in labels]
                text_tokens = clip.tokenize(text_prompts).to(self.device)
                
                # Calculate similarities
                with torch.no_grad():
                    logits_per_image, logits_per_text = self.clip_model(
                        image_tensor, text_tokens
                    )
                    probs = logits_per_image.softmax(dim=-1).cpu().numpy()[0]
                
                # Get top results for this category
                top_indices = np.argsort(probs)[::-1][:3]  # Top 3
                category_results = []
                
                for idx in top_indices:
                    if probs[idx] > 0.01:  # Minimum threshold
                        category_results.append({
                            "label": labels[idx],
                            "confidence": float(probs[idx]),
                            "prompt": text_prompts[idx]
                        })
                
                classification_results[category] = category_results
            
            return classification_results
            
        except Exception as e:
            logger.error(f"❌ CLIP analysis failed: {e}")
            return {}
    
    def _run_blip_captioning(self, image: Image.Image) -> str:
        """Run BLIP2 image captioning"""
        try:
            # Process image
            inputs = self.blip_processor(image, return_tensors="pt")
            
            # Move to device if needed
            if self.device == "cuda":
                inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Generate caption
            with torch.no_grad():
                out = self.blip_model.generate(**inputs, max_length=50, num_beams=5)
            
            # Decode caption
            caption = self.blip_processor.decode(out[0], skip_special_tokens=True)
            
            return caption
            
        except Exception as e:
            logger.error(f"❌ BLIP captioning failed: {e}")
            return ""
    
    def _calculate_semantic_confidence(self, results: Dict[str, Any]) -> float:
        """Calculate overall semantic confidence"""
        try:
            confidences = []
            
            # CLIP confidence (max across categories)
            classification = results.get("classification", {})
            for category_results in classification.values():
                if category_results:
                    max_conf = max(r["confidence"] for r in category_results)
                    confidences.append(max_conf)
            
            # BLIP confidence (based on caption length and content)
            caption = results.get("caption", "")
            if caption:
                # Simple heuristic: longer, more descriptive captions = higher confidence
                caption_confidence = min(len(caption.split()) / 10.0, 0.9)
                confidences.append(caption_confidence)
            
            # Overall confidence
            if confidences:
                return float(np.mean(confidences))
            else:
                return 0.0
                
        except Exception as e:
            logger.warning(f"⚠️ Confidence calculation failed: {e}")
            return 0.0
    
    def describe_object(
        self, 
        image: Union[np.ndarray, Image.Image],
        bbox: Dict[str, float],
        detected_class: str
    ) -> str:
        """
        Generate intelligent object description
        
        Args:
            image: Source image
            bbox: Object bounding box
            detected_class: Initially detected class
            
        Returns:
            Intelligent description
        """
        try:
            # Get semantic analysis
            semantic_results = self.analyze_image_semantics(image, bbox)
            
            # Extract key information
            caption = semantic_results.get("caption", "")
            classification = semantic_results.get("classification", {})
            
            # Find best classification match
            best_matches = []
            for category, results in classification.items():
                if results:
                    best_match = results[0]  # Highest confidence in category
                    if best_match["confidence"] > 0.1:
                        best_matches.append((category, best_match))
            
            # Generate description
            if caption:
                description = f"This appears to be {caption.lower()}"
                
                # Add classification insights
                if best_matches:
                    top_match = max(best_matches, key=lambda x: x[1]["confidence"])
                    category, match_info = top_match
                    
                    if match_info["confidence"] > 0.3:
                        description += f", specifically identified as a {match_info['label']}"
                        description += f" with {match_info['confidence']:.1%} confidence"
                
                # Compare with original detection
                if detected_class.lower() not in description.lower():
                    description += f". Originally detected as '{detected_class}'"
                
                return description + "."
            
            else:
                # Fallback description
                if best_matches:
                    top_match = max(best_matches, key=lambda x: x[1]["confidence"])
                    category, match_info = top_match
                    return f"This appears to be a {match_info['label']} ({category} category) with {match_info['confidence']:.1%} confidence."
                else:
                    return f"Object detected as '{detected_class}' with limited semantic information available."
                    
        except Exception as e:
            logger.error(f"❌ Object description failed: {e}")
            return f"Object detected as '{detected_class}' (description generation failed)."
    
    def get_model_status(self) -> Dict[str, Any]:
        """Get status of semantic models"""
        return {
            "clip": {
                "available": CLIP_AVAILABLE,
                "loaded": self.clip_model is not None,
                "device": self.device if self.clip_model else None
            },
            "blip": {
                "available": BLIP_AVAILABLE,
                "loaded": self.blip_model is not None,
                "device": self.device if self.blip_model else None
            },
            "categories": list(self.classification_categories.keys()),
            "total_labels": sum(len(labels) for labels in self.classification_categories.values())
        }
    
    def zero_shot_classify(
        self, 
        image: Union[np.ndarray, Image.Image],
        custom_labels: List[str],
        bbox: Optional[Dict[str, float]] = None
    ) -> List[Dict[str, Any]]:
        """
        Zero-shot classification with custom labels
        
        Args:
            image: Input image
            custom_labels: Custom classification labels
            bbox: Optional bounding box
            
        Returns:
            Classification results
        """
        try:
            if not self.clip_model:
                return []
            
            # Prepare image
            if isinstance(image, np.ndarray):
                if image.shape[2] == 3:
                    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                pil_image = Image.fromarray(image)
            else:
                pil_image = image
            
            # Extract region if bbox provided
            if bbox:
                x1, y1 = int(bbox["x1"]), int(bbox["y1"])
                x2, y2 = int(bbox["x2"]), int(bbox["y2"])
                pil_image = pil_image.crop((x1, y1, x2, y2))
            
            # Prepare for CLIP
            image_tensor = self.clip_preprocess(pil_image).unsqueeze(0).to(self.device)
            text_prompts = [f"a photo of a {label}" for label in custom_labels]
            text_tokens = clip.tokenize(text_prompts).to(self.device)
            
            # Calculate similarities
            with torch.no_grad():
                logits_per_image, logits_per_text = self.clip_model(
                    image_tensor, text_tokens
                )
                probs = logits_per_image.softmax(dim=-1).cpu().numpy()[0]
            
            # Format results
            results = []
            for i, (label, confidence) in enumerate(zip(custom_labels, probs)):
                results.append({
                    "label": label,
                    "confidence": float(confidence),
                    "prompt": text_prompts[i],
                    "rank": i + 1
                })
            
            # Sort by confidence
            results.sort(key=lambda x: x["confidence"], reverse=True)
            
            return results
            
        except Exception as e:
            logger.error(f"❌ Zero-shot classification failed: {e}")
            return []