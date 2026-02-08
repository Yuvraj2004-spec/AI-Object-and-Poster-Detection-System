"""
Advanced Image Preprocessing for Maximum Detection Accuracy
Implements state-of-the-art image enhancement techniques
"""

import cv2
import numpy as np
from typing import Tuple, Optional
from PIL import Image, ImageEnhance
import logging

logger = logging.getLogger(__name__)


class AdvancedPreprocessor:
    """Advanced image preprocessing for maximum detection accuracy"""
    
    def __init__(self):
        self.target_size = (640, 640)
        
    def preprocess_for_detection(self, image: np.ndarray) -> np.ndarray:
        """
        Complete preprocessing pipeline for maximum accuracy
        
        Args:
            image: Input image (BGR format)
            
        Returns:
            Enhanced image ready for detection
        """
        try:
            # Step 1: Denoise while preserving edges
            enhanced = self.denoise_image(image)
            
            # Step 2: Enhance contrast adaptively
            enhanced = self.adaptive_contrast_enhancement(enhanced)
            
            # Step 3: Improve sharpness
            enhanced = self.enhance_sharpness(enhanced)
            
            # Step 4: Color correction
            enhanced = self.auto_color_correction(enhanced)
            
            # Step 5: Normalize lighting
            enhanced = self.normalize_illumination(enhanced)
            
            logger.info("✅ Advanced preprocessing completed successfully")
            return enhanced
            
        except Exception as e:
            logger.warning(f"⚠️ Preprocessing failed: {e}, returning original")
            return image
    
    def denoise_image(self, image: np.ndarray) -> np.ndarray:
        """Advanced denoising while preserving edges"""
        try:
            # Use bilateral filter to reduce noise while keeping edges sharp
            denoised = cv2.bilateralFilter(image, d=9, sigmaColor=75, sigmaSpace=75)
            
            # Apply Non-Local Means Denoising for additional noise reduction
            denoised = cv2.fastNlMeansDenoisingColored(denoised, None, 10, 10, 7, 21)
            
            return denoised
        except Exception as e:
            logger.warning(f"Denoising failed: {e}")
            return image
    
    def adaptive_contrast_enhancement(self, image: np.ndarray) -> np.ndarray:
        """CLAHE (Contrast Limited Adaptive Histogram Equalization)"""
        try:
            # Convert to LAB color space
            lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)
            
            # Apply CLAHE to L channel
            clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
            l = clahe.apply(l)
            
            # Merge channels back
            enhanced_lab = cv2.merge([l, a, b])
            enhanced = cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2BGR)
            
            return enhanced
        except Exception as e:
            logger.warning(f"Contrast enhancement failed: {e}")
            return image
    
    def enhance_sharpness(self, image: np.ndarray) -> np.ndarray:
        """Enhance image sharpness using unsharp masking"""
        try:
            # Create Gaussian blur
            gaussian = cv2.GaussianBlur(image, (0, 0), 2.0)
            
            # Unsharp mask
            sharpened = cv2.addWeighted(image, 1.5, gaussian, -0.5, 0)
            
            return sharpened
        except Exception as e:
            logger.warning(f"Sharpness enhancement failed: {e}")
            return image
    
    def auto_color_correction(self, image: np.ndarray) -> np.ndarray:
        """Automatic color correction using white balance"""
        try:
            # Simple white balance
            result = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
            avg_a = np.average(result[:, :, 1])
            avg_b = np.average(result[:, :, 2])
            
            result[:, :, 1] = result[:, :, 1] - ((avg_a - 128) * (result[:, :, 0] / 255.0) * 1.1)
            result[:, :, 2] = result[:, :, 2] - ((avg_b - 128) * (result[:, :, 0] / 255.0) * 1.1)
            
            result = cv2.cvtColor(result, cv2.COLOR_LAB2BGR)
            return result
        except Exception as e:
            logger.warning(f"Color correction failed: {e}")
            return image
    
    def normalize_illumination(self, image: np.ndarray) -> np.ndarray:
        """Normalize illumination across the image"""
        try:
            # Convert to float
            img_float = image.astype(np.float32) / 255.0
            
            # Create illumination map
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            blur = cv2.GaussianBlur(gray, (0, 0), sigmaX=20)
            
            # Normalize each channel
            for i in range(3):
                channel = img_float[:, :, i]
                blur_float = blur.astype(np.float32) / 255.0
                normalized = channel / (blur_float + 0.01)
                img_float[:, :, i] = np.clip(normalized, 0, 1)
            
            # Convert back to uint8
            result = (img_float * 255).astype(np.uint8)
            return result
        except Exception as e:
            logger.warning(f"Illumination normalization failed: {e}")
            return image
    
    def multi_scale_resize(self, image: np.ndarray, scales: list = [1.0, 1.2, 0.8]) -> list:
        """Create multiple scales for detection"""
        scaled_images = []
        h, w = image.shape[:2]
        
        for scale in scales:
            new_w = int(w * scale)
            new_h = int(h * scale)
            scaled = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
            scaled_images.append(scaled)
        
        return scaled_images
    
    def prepare_for_yolo(self, image: np.ndarray, target_size: Tuple[int, int] = (640, 640)) -> np.ndarray:
        """Prepare image for YOLO with optimal resizing"""
        try:
            h, w = image.shape[:2]
            
            # Calculate aspect ratio preserving dimensions
            scale = min(target_size[0] / w, target_size[1] / h)
            new_w = int(w * scale)
            new_h = int(h * scale)
            
            # Resize with high-quality interpolation
            resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
            
            # Create padded image
            top = (target_size[1] - new_h) // 2
            bottom = target_size[1] - new_h - top
            left = (target_size[0] - new_w) // 2
            right = target_size[0] - new_w - left
            
            padded = cv2.copyMakeBorder(
                resized, top, bottom, left, right,
                cv2.BORDER_CONSTANT, value=(114, 114, 114)
            )
            
            return padded
        except Exception as e:
            logger.warning(f"YOLO preparation failed: {e}")
            return cv2.resize(image, target_size, interpolation=cv2.INTER_LINEAR)
    
    def enhance_low_light(self, image: np.ndarray) -> np.ndarray:
        """Enhance low-light images"""
        try:
            # Check if image is low-light
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            avg_brightness = np.mean(gray)
            
            if avg_brightness < 100:  # Low light condition
                # Apply gamma correction
                gamma = 1.5
                inv_gamma = 1.0 / gamma
                table = np.array([((i / 255.0) ** inv_gamma) * 255
                                  for i in np.arange(0, 256)]).astype("uint8")
                enhanced = cv2.LUT(image, table)
                return enhanced
            
            return image
        except Exception as e:
            logger.warning(f"Low-light enhancement failed: {e}")
            return image


def apply_advanced_preprocessing(image: np.ndarray) -> np.ndarray:
    """
    Convenience function for quick preprocessing
    
    Args:
        image: Input image in BGR format
        
    Returns:
        Preprocessed image
    """
    preprocessor = AdvancedPreprocessor()
    return preprocessor.preprocess_for_detection(image)
