"""
Image processing utilities
"""

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from typing import List, Union, Tuple, Optional
import io
import base64

from detection.models import Detection, BoundingBox
from utils.logger import setup_logger

logger = setup_logger(__name__)

class ImageProcessor:
    """Utility class for image processing operations"""
    
    def __init__(self):
        self.supported_formats = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp'}
    
    async def process_upload(self, image_data: bytes, fast_mode: bool = True) -> Image.Image:
        """Fast image processing optimized for speed"""
        try:
            # Convert bytes to PIL Image
            image = Image.open(io.BytesIO(image_data))
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            if fast_mode:
                # FAST MODE: Skip all heavy processing
                # Only resize if image is huge
                max_size = 1280
                if max(image.size) > max_size:
                    ratio = max_size / max(image.size)
                    new_size = (int(image.size[0] * ratio), int(image.size[1] * ratio))
                    image = image.resize(new_size, Image.LANCZOS)
                
                logger.info(f"⚡ Fast processing - Size: {image.size}")
                return image
            else:
                # SLOW MODE: Full enhancement (legacy)
                if not self.validate_image(image):
                    raise ValueError("Invalid or corrupted image")
                image = self.enhance_image_quality(image)
                image = self.intelligent_resize(image)
                image = self.apply_noise_reduction(image)
                logger.info(f"✅ Full processing - Size: {image.size}")
                return image
            
        except Exception as e:
            logger.error(f"❌ Failed to process image: {e}")
            raise ValueError(f"Invalid image data: {e}")
    
    def validate_image(self, image: Image.Image) -> bool:
        """Comprehensive image validation"""
        try:
            # Check minimum dimensions
            if image.size[0] < 50 or image.size[1] < 50:
                logger.warning("⚠️ Image too small for reliable detection")
                return False
            
            # Check maximum dimensions
            if image.size[0] > 10000 or image.size[1] > 10000:
                logger.warning("⚠️ Image too large - may cause memory issues")
                return False
            
            # Check aspect ratio extremes
            aspect_ratio = max(image.size) / min(image.size)
            if aspect_ratio > 20:
                logger.warning("⚠️ Extreme aspect ratio detected")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Image validation failed: {e}")
            return False
    
    def enhance_image_quality(self, image: Image.Image) -> Image.Image:
        """Apply quality enhancement techniques"""
        try:
            # Convert to OpenCV format for advanced processing
            cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            # Apply adaptive histogram equalization
            lab = cv2.cvtColor(cv_image, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            l = clahe.apply(l)
            enhanced = cv2.merge([l, a, b])
            enhanced = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
            
            # Apply slight sharpening
            kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
            enhanced = cv2.filter2D(enhanced, -1, kernel * 0.1 + np.eye(3) * 0.9)
            
            # Convert back to PIL
            enhanced_pil = Image.fromarray(cv2.cvtColor(enhanced, cv2.COLOR_BGR2RGB))
            
            logger.info("🎨 Applied image quality enhancement")
            return enhanced_pil
            
        except Exception as e:
            logger.warning(f"Image enhancement failed, using original: {e}")
            return image
    
    def intelligent_resize(self, image: Image.Image) -> Image.Image:
        """Intelligent resizing based on content and detection needs"""
        try:
            width, height = image.size
            
            # Calculate optimal size based on content analysis
            total_pixels = width * height
            
            # For YOLO detection, optimal input is around 640x640 to 1280x1280
            if total_pixels > 1920 * 1920:  # Very large images
                # Resize to maintain aspect ratio while keeping within limits
                if width > height:
                    new_width = 1280
                    new_height = int(height * 1280 / width)
                else:
                    new_height = 1280
                    new_width = int(width * 1280 / height)
                    
                image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
                logger.info(f"📏 Intelligently resized to {image.size} for optimal detection")
                
            elif total_pixels < 640 * 480:  # Small images
                # Upscale small images for better detection
                scale_factor = min(2.0, (640 * 480) / total_pixels) ** 0.5
                new_width = int(width * scale_factor)
                new_height = int(height * scale_factor)
                image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
                logger.info(f"🔍 Upscaled small image to {image.size}")
            
            return image
            
        except Exception as e:
            logger.warning(f"Intelligent resize failed: {e}")
            return image
    
    def apply_noise_reduction(self, image: Image.Image) -> Image.Image:
        """Apply noise reduction for cleaner detection"""
        try:
            # Convert to OpenCV format
            cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            # Apply bilateral filter for noise reduction while preserving edges
            denoised = cv2.bilateralFilter(cv_image, 5, 50, 50)
            
            # Convert back to PIL
            clean_image = Image.fromarray(cv2.cvtColor(denoised, cv2.COLOR_BGR2RGB))
            
            logger.info("🧹 Applied noise reduction")
            return clean_image
            
        except Exception as e:
            logger.warning(f"Noise reduction failed: {e}")
            return image
    
    async def draw_annotations(
        self, 
        image: Union[Image.Image, np.ndarray], 
        detections: List[Detection],
        colors: Optional[List[Tuple[int, int, int]]] = None
    ) -> Image.Image:
        """Enhanced annotation drawing with improved visual quality and accuracy indicators"""
        try:
            # Convert to PIL Image if numpy array
            if isinstance(image, np.ndarray):
                image = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
            
            # Make a copy to avoid modifying original
            annotated_image = image.copy()
            draw = ImageDraw.Draw(annotated_image)
            
            # Enhanced color scheme with confidence-based styling
            if colors is None:
                colors = {
                    'high': (0, 255, 0),      # Green for high confidence
                    'medium': (255, 165, 0),  # Orange for medium confidence
                    'low': (255, 0, 0),       # Red for low confidence
                    'experimental': (128, 0, 128)  # Purple for experimental
                }
            
            # Adaptive font sizing based on image size
            img_size = max(image.size)
            font_size = max(12, min(24, img_size // 40))
            
            try:
                font = ImageFont.truetype("arial.ttf", font_size)
                small_font = ImageFont.truetype("arial.ttf", max(10, font_size - 4))
            except:
                font = ImageFont.load_default()
                small_font = ImageFont.load_default()
            
            for i, detection in enumerate(detections):
                # Determine color based on confidence level
                confidence_level = getattr(detection, 'confidence_level', 'medium')
                if isinstance(colors, dict):
                    color = colors.get(confidence_level, colors.get('medium', (255, 165, 0)))
                else:
                    color = colors[i % len(colors)]
                
                bbox = detection.bbox
                
                # Enhanced bounding box with confidence-based thickness
                confidence = detection.confidence
                thickness = 3 if confidence > 0.8 else 2 if confidence > 0.5 else 1
                
                # Draw multiple lines for thickness effect
                for t in range(thickness):
                    draw.rectangle(
                        [bbox.x1 - t, bbox.y1 - t, bbox.x2 + t, bbox.y2 + t],
                        outline=color,
                        width=2
                    )
                
                # Enhanced label with confidence and accuracy indicators
                base_label = detection.class_name
                confidence_text = f"({detection.confidence:.1%})"
                
                # Add accuracy indicators
                accuracy_indicator = ""
                if hasattr(detection, 'additional_info'):
                    analysis_reliability = detection.additional_info.get('analysis_reliability', 'experimental')
                    if analysis_reliability == 'experimental':
                        accuracy_indicator = " [EXPERIMENTAL]"
                    elif analysis_reliability == 'insufficient_data':
                        accuracy_indicator = " [LOW DATA]"
                
                full_label = f"{base_label} {confidence_text}{accuracy_indicator}"
                
                # Get text size for background
                try:
                    bbox_text = draw.textbbox((0, 0), full_label, font=font)
                    text_width = bbox_text[2] - bbox_text[0]
                    text_height = bbox_text[3] - bbox_text[1]
                except:
                    # Fallback for older PIL versions
                    text_width, text_height = draw.textsize(full_label, font=font)
                
                # Enhanced label background with transparency effect
                label_bg_color = (*color[:3], 180)  # Semi-transparent
                label_y = max(0, bbox.y1 - text_height - 5)
                
                # Draw label background
                draw.rectangle(
                    [bbox.x1, label_y, bbox.x1 + text_width + 8, label_y + text_height + 4],
                    fill=color,
                    outline=None
                )
                
                # Draw main label text
                draw.text(
                    (bbox.x1 + 4, label_y + 2), 
                    full_label, 
                    fill=(255, 255, 255),  # White text
                    font=font
                )
                
                # Draw additional info if available
                if hasattr(detection, 'additional_info') and detection.additional_info:
                    additional_lines = []
                    
                    # Brand information
                    brands = detection.additional_info.get('possible_brands', [])
                    if brands:
                        brand_text = f"Possible: {', '.join(brands[:2])}"
                        additional_lines.append(brand_text)
                    
                    # Size and characteristics
                    size_cat = detection.additional_info.get('size_category', '')
                    if size_cat and size_cat != 'medium':
                        additional_lines.append(f"Size: {size_cat}")
                    
                    # Draw additional info with smaller font
                    info_y = bbox.y2 + 5
                    for line in additional_lines[:2]:  # Limit to 2 lines
                        try:
                            info_bbox = draw.textbbox((0, 0), line, font=small_font)
                            info_width = info_bbox[2] - info_bbox[0]
                            info_height = info_bbox[3] - info_bbox[1]
                        except:
                            info_width, info_height = draw.textsize(line, font=small_font)
                        
                        # Semi-transparent background for additional info
                        draw.rectangle(
                            [bbox.x1, info_y, bbox.x1 + info_width + 6, info_y + info_height + 2],
                            fill=(0, 0, 0, 120),  # Semi-transparent black
                            outline=None
                        )
                        
                        draw.text(
                            (bbox.x1 + 3, info_y + 1), 
                            line, 
                            fill=(200, 200, 200),  # Light gray text
                            font=small_font
                        )
                        
                        info_y += info_height + 3
            
            logger.info(f"✅ Annotated image with {len(detections)} detections")
            return annotated_image
            
        except Exception as e:
            logger.error(f"❌ Failed to draw annotations: {e}")
            return image if isinstance(image, Image.Image) else Image.fromarray(image)
    
    def resize_image(
        self, 
        image: Union[Image.Image, np.ndarray], 
        target_size: Tuple[int, int],
        maintain_aspect: bool = True
    ) -> Union[Image.Image, np.ndarray]:
        """Resize image to target size"""
        try:
            if isinstance(image, Image.Image):
                if maintain_aspect:
                    image.thumbnail(target_size, Image.Resampling.LANCZOS)
                    return image
                else:
                    return image.resize(target_size, Image.Resampling.LANCZOS)
            else:
                # OpenCV array
                if maintain_aspect:
                    h, w = image.shape[:2]
                    target_w, target_h = target_size
                    
                    # Calculate scaling factor
                    scale = min(target_w / w, target_h / h)
                    new_w, new_h = int(w * scale), int(h * scale)
                    
                    return cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)
                else:
                    return cv2.resize(image, target_size, interpolation=cv2.INTER_LANCZOS4)
                    
        except Exception as e:
            logger.error(f"❌ Failed to resize image: {e}")
            return image
    
    def enhance_image(self, image: Image.Image) -> Image.Image:
        """Apply basic image enhancements"""
        try:
            from PIL import ImageEnhance
            
            # Enhance contrast
            enhancer = ImageEnhance.Contrast(image)
            image = enhancer.enhance(1.1)
            
            # Enhance sharpness
            enhancer = ImageEnhance.Sharpness(image)
            image = enhancer.enhance(1.1)
            
            return image
            
        except Exception as e:
            logger.error(f"❌ Failed to enhance image: {e}")
            return image
    
    def image_to_base64(self, image: Image.Image, format: str = 'JPEG') -> str:
        """Convert PIL Image to base64 string"""
        try:
            buffer = io.BytesIO()
            image.save(buffer, format=format)
            img_str = base64.b64encode(buffer.getvalue()).decode()
            return f"data:image/{format.lower()};base64,{img_str}"
            
        except Exception as e:
            logger.error(f"❌ Failed to convert to base64: {e}")
            return ""
    
    def base64_to_image(self, base64_string: str) -> Image.Image:
        """Convert base64 string to PIL Image"""
        try:
            # Remove data URL prefix if present
            if base64_string.startswith('data:image'):
                base64_string = base64_string.split(',')[1]
            
            image_data = base64.b64decode(base64_string)
            return Image.open(io.BytesIO(image_data))
            
        except Exception as e:
            logger.error(f"❌ Failed to convert from base64: {e}")
            raise ValueError(f"Invalid base64 image data: {e}")
    
    def apply_blur(self, image: Union[Image.Image, np.ndarray], blur_strength: int = 5) -> Union[Image.Image, np.ndarray]:
        """Apply blur effect to image"""
        try:
            if isinstance(image, Image.Image):
                from PIL import ImageFilter
                return image.filter(ImageFilter.GaussianBlur(radius=blur_strength))
            else:
                return cv2.GaussianBlur(image, (blur_strength*2+1, blur_strength*2+1), 0)
                
        except Exception as e:
            logger.error(f"❌ Failed to apply blur: {e}")
            return image
    
    def crop_detection_region(
        self, 
        image: Union[Image.Image, np.ndarray], 
        bbox: BoundingBox,
        padding: int = 10
    ) -> Union[Image.Image, np.ndarray]:
        """Crop image to detection region with optional padding"""
        try:
            x1 = max(0, int(bbox.x1 - padding))
            y1 = max(0, int(bbox.y1 - padding))
            x2 = int(bbox.x2 + padding)
            y2 = int(bbox.y2 + padding)
            
            if isinstance(image, Image.Image):
                w, h = image.size
                x2 = min(w, x2)
                y2 = min(h, y2)
                return image.crop((x1, y1, x2, y2))
            else:
                h, w = image.shape[:2]
                x2 = min(w, x2)
                y2 = min(h, y2)
                return image[y1:y2, x1:x2]
                
        except Exception as e:
            logger.error(f"❌ Failed to crop region: {e}")
            return image