"""
High-Accuracy Detection API Routes
Uses ensemble detection and advanced preprocessing
"""

from fastapi import APIRouter, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
from typing import Optional, List
import logging
import time
import uuid
from pathlib import Path
import cv2
import numpy as np
import json
from datetime import datetime

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from detection.ensemble_detector import EnsembleDetector
from utils.advanced_preprocessing import AdvancedPreprocessor

logger = logging.getLogger(__name__)

router = APIRouter()

# Global detector instance
ensemble_detector = None
preprocessor = AdvancedPreprocessor()


async def get_detector():
    """Get or initialize the ensemble detector"""
    global ensemble_detector
    if ensemble_detector is None:
        ensemble_detector = EnsembleDetector()
        await ensemble_detector.load_models()
    return ensemble_detector


@router.post("/detect/high-accuracy")
async def detect_high_accuracy(
    image: UploadFile = File(...),
    confidence_threshold: float = Form(0.15),
    use_ensemble: bool = Form(True),
    use_multiscale: bool = Form(True),
    save_result: bool = Form(True)
):
    """
    High-accuracy detection endpoint using ensemble and multi-scale detection
    
    Args:
        image: Image file to analyze
        confidence_threshold: Minimum confidence (lower = more detections)
        use_ensemble: Use ensemble detection (multiple models)
        use_multiscale: Use multi-scale detection
        save_result: Save detection results to disk
        
    Returns:
        Comprehensive detection results with accuracy metrics
    """
    start_time = time.time()
    detection_id = str(uuid.uuid4())
    
    try:
        logger.info(f"🔍 Starting high-accuracy detection (ID: {detection_id})")
        logger.info(f"📊 Parameters: conf={confidence_threshold}, ensemble={use_ensemble}, multiscale={use_multiscale}")
        
        # Validate confidence threshold
        if not 0.0 <= confidence_threshold <= 1.0:
            return JSONResponse(
                status_code=400,
                content={
                    "success": False,
                    "error": "Invalid confidence threshold",
                    "message": "Confidence must be between 0.0 and 1.0"
                }
            )
        
        # Read and process image
        contents = await image.read()
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image file")
        
        original_shape = img.shape[:2]
        logger.info(f"📸 Image loaded: {original_shape[1]}x{original_shape[0]}")
        
        # Get detector
        detector = await get_detector()
        
        # Perform detection
        detections = await detector.detect(
            img,
            confidence_threshold=confidence_threshold,
            use_ensemble=use_ensemble,
            use_multiscale=use_multiscale
        )
        
        # Convert detections to response format
        detection_list = []
        for det in detections:
            x1, y1, x2, y2 = det.bbox
            detection_list.append({
                'class_id': det.class_id,
                'class_name': det.class_name,
                'confidence': float(det.confidence),
                'bbox': {
                    'x1': float(x1),
                    'y1': float(y1),
                    'x2': float(x2),
                    'y2': float(y2)
                },
                'area': float(det.area),
                'aspect_ratio': float(det.aspect_ratio),
                'center': {
                    'x': float(det.center[0]),
                    'y': float(det.center[1])
                }
            })
        
        # Draw detections on image
        annotated_img = img.copy()
        for det in detections:
            x1, y1, x2, y2 = [int(v) for v in det.bbox]
            
            # Draw bounding box
            cv2.rectangle(annotated_img, (x1, y1), (x2, y2), (0, 255, 0), 2)
            
            # Draw label
            label = f"{det.class_name} {det.confidence:.2f}"
            label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)
            cv2.rectangle(
                annotated_img,
                (x1, y1 - label_size[1] - 10),
                (x1 + label_size[0], y1),
                (0, 255, 0),
                -1
            )
            cv2.putText(
                annotated_img,
                label,
                (x1, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 0, 0),
                2
            )
        
        # Calculate statistics
        processing_time = (time.time() - start_time) * 1000
        
        confidences = [d.confidence for d in detections]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0
        
        # Count by class
        class_counts = {}
        for det in detections:
            class_counts[det.class_name] = class_counts.get(det.class_name, 0) + 1
        
        # Save results if requested
        result_files = {}
        if save_result:
            output_dir = Path("outputs")
            output_dir.mkdir(exist_ok=True)
            
            # Save annotated image
            img_path = output_dir / f"{detection_id}.jpg"
            cv2.imwrite(str(img_path), annotated_img)
            result_files['annotated_image'] = str(img_path)
            
            # Save JSON results
            json_path = output_dir / f"{detection_id}.json"
            with open(json_path, 'w') as f:
                json.dump({
                    'detection_id': detection_id,
                    'timestamp': datetime.now().isoformat(),
                    'image_shape': list(original_shape),
                    'detections': detection_list,
                    'statistics': {
                        'total_detections': len(detections),
                        'avg_confidence': avg_confidence,
                        'class_counts': class_counts,
                        'processing_time_ms': processing_time
                    }
                }, f, indent=2)
            result_files['json_results'] = str(json_path)
            
            logger.info(f"💾 Results saved: {len(result_files)} files")
        
        # Prepare response
        response = {
            'success': True,
            'detection_id': detection_id,
            'image_info': {
                'width': original_shape[1],
                'height': original_shape[0],
                'filename': image.filename
            },
            'detections': detection_list,
            'statistics': {
                'total_detections': len(detections),
                'avg_confidence': float(avg_confidence),
                'max_confidence': float(max(confidences)) if confidences else 0,
                'min_confidence': float(min(confidences)) if confidences else 0,
                'class_counts': class_counts,
                'unique_classes': len(class_counts),
                'processing_time_ms': round(processing_time, 2)
            },
            'settings': {
                'confidence_threshold': confidence_threshold,
                'use_ensemble': use_ensemble,
                'use_multiscale': use_multiscale
            },
            'model_info': detector.get_model_info(),
            'files': result_files if save_result else {}
        }
        
        logger.info(f"✅ Detection complete: {len(detections)} objects in {processing_time:.0f}ms")
        
        return JSONResponse(content=response)
        
    except Exception as e:
        logger.error(f"❌ Detection failed: {e}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                'success': False,
                'error': str(e),
                'detection_id': detection_id
            }
        )


@router.get("/detect/models-info")
async def get_models_info():
    """Get information about loaded models"""
    try:
        detector = await get_detector()
        info = detector.get_model_info()
        
        return JSONResponse(content={
            'success': True,
            'models': info
        })
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                'success': False,
                'error': str(e)
            }
        )


@router.post("/detect/preprocess-test")
async def test_preprocessing(
    image: UploadFile = File(...)
):
    """Test advanced preprocessing on an image"""
    try:
        # Read image
        contents = await image.read()
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image")
        
        # Apply preprocessing
        enhanced = preprocessor.preprocess_for_detection(img)
        
        # Save comparison
        output_dir = Path("outputs")
        output_dir.mkdir(exist_ok=True)
        
        test_id = str(uuid.uuid4())
        original_path = output_dir / f"{test_id}_original.jpg"
        enhanced_path = output_dir / f"{test_id}_enhanced.jpg"
        
        cv2.imwrite(str(original_path), img)
        cv2.imwrite(str(enhanced_path), enhanced)
        
        return JSONResponse(content={
            'success': True,
            'files': {
                'original': str(original_path),
                'enhanced': str(enhanced_path)
            }
        })
        
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                'success': False,
                'error': str(e)
            }
        )
