"""
Detection API routes
"""

from fastapi import APIRouter, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from typing import Optional, List
import asyncio
from pathlib import Path
import uuid

from detection.detector import ObjectDetector, PosterDetector
from detection.models import DetectionResult, DetectionType
from utils.image_processor import ImageProcessor
from utils.logger import setup_logger

router = APIRouter()
logger = setup_logger(__name__)

# Initialize detectors
object_detector = ObjectDetector()
poster_detector = PosterDetector()
image_processor = ImageProcessor()

@router.post("/detect")
async def detect_objects(
    image: UploadFile = File(...),
    detection_type: str = Form("objects"),
    confidence_threshold: float = Form(0.25),
    save_result: bool = Form(False)
):
    """
    Enhanced object/poster detection with comprehensive accuracy metrics
    
    Args:
        image: Image file to analyze
        detection_type: Type of detection ('objects' or 'posters')
        confidence_threshold: Minimum confidence for detections
        save_result: Whether to save detection results
    
    Returns:
        Enhanced JSON response with detailed detection results, confidence metrics, and accuracy indicators
    """
    detection_start_time = asyncio.get_event_loop().time()
    
    try:
        # Enhanced input validation
        if not image.content_type.startswith('image/'):
            raise HTTPException(
                status_code=400, 
                detail={
                    "error": "Invalid file type",
                    "message": "File must be an image (JPEG, PNG, BMP, TIFF, WEBP)",
                    "received_type": image.content_type
                }
            )
        
        # Validate confidence threshold
        if not 0.0 <= confidence_threshold <= 1.0:
            raise HTTPException(
                status_code=400,
                detail={
                    "error": "Invalid confidence threshold", 
                    "message": "Confidence threshold must be between 0.0 and 1.0",
                    "received_value": confidence_threshold
                }
            )
        
        # Process image with FAST preprocessing
        logger.info(f"⚡ Starting FAST detection - Type: {detection_type}, Threshold: {confidence_threshold}")
        image_data = await image.read()
        processed_image = await image_processor.process_upload(image_data, fast_mode=True)
        
        # Select detector with enhanced validation
        if detection_type.lower() == "objects":
            detector = object_detector
            if not detector.is_loaded:
                raise HTTPException(
                    status_code=503,
                    detail={
                        "error": "Object detector not ready",
                        "message": "Object detection model is not loaded. Please try again in a moment."
                    }
                )
        elif detection_type.lower() == "posters":
            detector = poster_detector
            if not detector.is_loaded:
                raise HTTPException(
                    status_code=503,
                    detail={
                        "error": "Poster detector not ready",
                        "message": "Poster detection model is not loaded. Please try again in a moment."
                    }
                )
        else:
            raise HTTPException(
                status_code=400, 
                detail={
                    "error": "Invalid detection type",
                    "message": "Detection type must be 'objects' or 'posters'",
                    "received_type": detection_type
                }
            )
        
        # Perform FAST detection
        results = await detector.detect(
            processed_image,
            confidence_threshold=confidence_threshold,
            fast_mode=True
        )
        
        # Calculate processing time
        processing_time = asyncio.get_event_loop().time() - detection_start_time
        
        # Enhanced metadata
        enhanced_metadata = {
            'processing_time_seconds': round(processing_time, 3),
            'image_size': processed_image.size,
            'detection_type': detection_type,
            'confidence_threshold': confidence_threshold,
            'total_detections': len(results.detections),
            'model_version': getattr(detector, 'model_version', 'YOLOv8n'),
            'accuracy_notes': [
                "All brand identifications are experimental and may not be accurate",
                "Results are for demonstration purposes - manual verification recommended",
                "Confidence scores reflect detection certainty, not identification accuracy"
            ]
        }
        
        # Add confidence distribution analysis
        if results.detections:
            confidences = [d.confidence for d in results.detections]
            enhanced_metadata['confidence_analysis'] = {
                'high_confidence_count': len([c for c in confidences if c > 0.8]),
                'medium_confidence_count': len([c for c in confidences if 0.5 < c <= 0.8]),
                'low_confidence_count': len([c for c in confidences if c <= 0.5]),
                'average_confidence': round(sum(confidences) / len(confidences), 3),
                'max_confidence': round(max(confidences), 3),
                'min_confidence': round(min(confidences), 3)
            }
        
        # Save results if requested
        if save_result:
            result_id = str(uuid.uuid4())
            await _save_detection_result(result_id, results, processed_image, enhanced_metadata)
            results.result_id = result_id
        
        logger.info(f"✅ Enhanced detection completed: {len(results.detections)} objects found in {processing_time:.3f}s")
        
        # Build enhanced response
        enhanced_response = {
            **results.dict(),
            'metadata': enhanced_metadata,
            'timestamp': results.timestamp.isoformat(),
            'api_version': '2.0',
            'status': 'success'
        }
        
        return JSONResponse(content=enhanced_response)
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        logger.error(f"❌ Detection failed: {e}")
        
        # Enhanced error response
        error_response = {
            'status': 'error',
            'error_type': type(e).__name__,
            'message': str(e),
            'timestamp': asyncio.get_event_loop().time(),
            'api_version': '2.0',
            'troubleshooting': {
                'suggestions': [
                    "Ensure the image is a valid format (JPEG, PNG, BMP, TIFF, WEBP)",
                    "Try reducing image size if it's very large",
                    "Check that the confidence threshold is between 0.0 and 1.0",
                    "Verify the detection type is 'objects' or 'posters'"
                ],
                'support': "If the issue persists, please check the server logs for detailed error information"
            }
        }
        
        raise HTTPException(status_code=500, detail=error_response)

@router.post("/detect/batch")
async def batch_detect(
    images: List[UploadFile] = File(...),
    detection_type: str = Form("objects"),
    confidence_threshold: float = Form(0.25)
):
    """
    Batch detection for multiple images
    """
    try:
        if len(images) > 10:  # Limit batch size
            raise HTTPException(status_code=400, detail="Maximum 10 images per batch")
        
        results = []
        
        for image in images:
            if not image.content_type.startswith('image/'):
                continue
                
            image_data = await image.read()
            processed_image = await image_processor.process_upload(image_data)
            
            # Select detector
            detector = object_detector if detection_type.lower() == "objects" else poster_detector
            
            # Perform detection
            detection_result = await detector.detect(
                processed_image,
                confidence_threshold=confidence_threshold
            )
            
            # Convert to dict with JSON serializable format
            result_dict = detection_result.dict()
            result_dict['timestamp'] = detection_result.timestamp.isoformat()
            
            results.append({
                "filename": image.filename,
                "detections": result_dict
            })
        
        logger.info(f"✅ Batch detection completed: {len(results)} images processed")
        
        return JSONResponse(content={
            "total_images": len(results),
            "results": results
        })
        
    except Exception as e:
        logger.error(f"❌ Batch detection failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/detect/history")
async def get_detection_history(limit: int = 10):
    """Get recent detection history"""
    try:
        # This would typically query a database
        # For now, return mock data
        history = [
            {
                "id": str(uuid.uuid4()),
                "timestamp": "2024-01-01T12:00:00Z",
                "detection_type": "objects",
                "objects_found": 5,
                "confidence_avg": 0.85
            }
        ]
        
        return JSONResponse(content={"history": history})
        
    except Exception as e:
        logger.error(f"❌ Failed to get history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/detect/stats")
async def get_detection_stats():
    """Get detection system statistics"""
    try:
        # Calculate real stats from outputs directory
        outputs_dir = Path("outputs")
        if outputs_dir.exists():
            result_files = list(outputs_dir.glob("*.json"))
            total_detections = len(result_files)
            
            # Count objects from recent results
            objects_count = 0
            processing_times = []
            
            for result_file in result_files[-50:]:  # Last 50 results
                try:
                    with open(result_file, 'r') as f:
                        import json
                        data = json.load(f)
                        objects_count += len(data.get('detections', []))
                        processing_times.append(data.get('processing_time_ms', 0))
                except:
                    continue
            
            avg_processing_time = sum(processing_times) / len(processing_times) if processing_times else 0
        else:
            total_detections = 0
            objects_count = 0
            avg_processing_time = 0
        
        stats = {
            "total_detections": total_detections,
            "objects_detected": objects_count,
            "average_processing_time_ms": round(avg_processing_time, 2),
            "models_loaded": len([object_detector, poster_detector]),
            "system_status": "operational",
            "supported_formats": ["JPG", "JPEG", "PNG", "BMP", "TIFF", "WEBP"],
            "max_file_size_mb": 10
        }
        
        return JSONResponse(content=stats)
        
    except Exception as e:
        logger.error(f"❌ Failed to get stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/detect/result/{result_id}")
async def get_detection_result(result_id: str):
    """Get detailed detection result by ID"""
    try:
        outputs_dir = Path("outputs")
        result_file = outputs_dir / f"{result_id}.json"
        
        if not result_file.exists():
            raise HTTPException(status_code=404, detail="Result not found")
        
        with open(result_file, 'r') as f:
            import json
            result_data = json.load(f)
        
        # Check if annotated image exists
        image_file = outputs_dir / f"{result_id}.jpg"
        original_file = outputs_dir / f"{result_id}_original.jpg"
        
        result_data.update({
            "annotated_image_available": image_file.exists(),
            "original_image_available": original_file.exists(),
            "annotated_image_url": f"/api/detect/image/{result_id}" if image_file.exists() else None,
            "original_image_url": f"/api/detect/image/{result_id}/original" if original_file.exists() else None
        })
        
        return JSONResponse(content=result_data)
        
    except Exception as e:
        logger.error(f"❌ Failed to get result: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def _save_detection_result(result_id: str, results: DetectionResult, image, metadata: dict = None):
    """Enhanced saving of detection results with comprehensive metadata"""
    try:
        outputs_dir = Path("outputs")
        outputs_dir.mkdir(exist_ok=True)
        
        # Prepare enhanced result data
        enhanced_result = {
            **results.dict(),
            'timestamp': results.timestamp.isoformat(),
            'result_id': result_id,
            'metadata': metadata or {},
            'save_info': {
                'saved_at': asyncio.get_event_loop().time(),
                'files_created': [],
                'api_version': '2.0'
            }
        }
        
        # Save comprehensive JSON results
        result_file = outputs_dir / f"{result_id}.json"
        with open(result_file, 'w', encoding='utf-8') as f:
            import json
            json.dump(enhanced_result, f, indent=2, ensure_ascii=False)
        enhanced_result['save_info']['files_created'].append(str(result_file))
        
        # Save enhanced annotated image
        annotated_image = await image_processor.draw_annotations(image, results.detections)
        image_file = outputs_dir / f"{result_id}.jpg"
        annotated_image.save(image_file, quality=95, optimize=True)
        enhanced_result['save_info']['files_created'].append(str(image_file))
        
        # Save original image for reference
        original_file = outputs_dir / f"{result_id}_original.jpg"
        image.save(original_file, quality=95, optimize=True)
        enhanced_result['save_info']['files_created'].append(str(original_file))
        
        # Update JSON with final save info
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(enhanced_result, f, indent=2, ensure_ascii=False)
        
        logger.info(f"💾 Enhanced results saved: {len(enhanced_result['save_info']['files_created'])} files created")
        logger.info(f"📊 Detection summary: {len(results.detections)} objects, metadata included")
        
    except Exception as e:
        logger.error(f"❌ Failed to save enhanced results: {e}")
        raise  # Re-raise to handle in calling function

@router.get("/detect/image/{result_id}")
async def get_annotated_image(result_id: str):
    """Serve annotated detection result image"""
    try:
        outputs_dir = Path("outputs")
        image_file = outputs_dir / f"{result_id}.jpg"
        
        if not image_file.exists():
            raise HTTPException(status_code=404, detail="Annotated image not found")
        
        return FileResponse(
            path=image_file,
            media_type="image/jpeg",
            filename=f"detection_result_{result_id}.jpg"
        )
        
    except Exception as e:
        logger.error(f"❌ Failed to serve image: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/detect/image/{result_id}/original")
async def get_original_image(result_id: str):
    """Serve original input image"""
    try:
        outputs_dir = Path("outputs")
        image_file = outputs_dir / f"{result_id}_original.jpg"
        
        if not image_file.exists():
            raise HTTPException(status_code=404, detail="Original image not found")
        
        return FileResponse(
            path=image_file,
            media_type="image/jpeg",
            filename=f"original_{result_id}.jpg"
        )
        
    except Exception as e:
        logger.error(f"❌ Failed to serve original image: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/detect/upload-and-analyze")
async def upload_and_analyze(
    image: UploadFile = File(...),
    detection_type: str = Form("objects"),
    confidence_threshold: float = Form(0.5),
    return_annotated_image: bool = Form(True)
):
    """
    Upload image and immediately analyze it - ULTRA FAST optimized for drag & drop
    
    This endpoint combines upload and detection in a single call,
    perfect for the drag & drop interface.
    """
    try:
        # Validate file type
        if not image.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Check file size (10MB limit)
        image_data = await image.read()
        if len(image_data) > 10 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="File too large (max 10MB)")
        
        # Process image with FAST mode
        processed_image = await image_processor.process_upload(image_data, fast_mode=True)
        
        # Select detector
        if detection_type.lower() == "objects":
            detector = object_detector
        elif detection_type.lower() == "posters":
            detector = poster_detector
        else:
            raise HTTPException(status_code=400, detail="Invalid detection type")
        
        # Perform FAST detection
        results = await detector.detect(
            processed_image,
            confidence_threshold=confidence_threshold,
            fast_mode=True
        )
        
        # Generate result ID
        result_id = str(uuid.uuid4())
        results.result_id = result_id
        
        # Save results and images
        await _save_detection_result(result_id, results, processed_image)
        
        # Prepare response
        response_data = results.dict()
        response_data['timestamp'] = results.timestamp.isoformat()
        response_data['original_filename'] = image.filename
        
        # Add image URLs if requested
        if return_annotated_image:
            response_data.update({
                "annotated_image_url": f"/api/detect/image/{result_id}",
                "original_image_url": f"/api/detect/image/{result_id}/original"
            })
        
        logger.info(f"⚡ FAST upload and analysis: {len(results.detections)} objects in {image.filename}")
        
        return JSONResponse(content=response_data)
        
    except Exception as e:
        logger.error(f"❌ Upload and analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))