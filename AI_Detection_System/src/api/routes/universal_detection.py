"""
Universal Detection API Route - Fusion Engine Integration
Handles all detection requests through the Universal Detection Engine
"""

from fastapi import APIRouter, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
from typing import Optional
import asyncio
from pathlib import Path
import uuid
import time
import numpy as np
from PIL import Image
import io

from detection.fusion_engine import UniversalDetectionEngine
from utils.logger import setup_logger

router = APIRouter()
logger = setup_logger(__name__)

# Initialize Universal Detection Engine
universal_engine = None

async def get_universal_engine():
    """Get or initialize the universal detection engine"""
    global universal_engine
    
    if universal_engine is None:
        try:
            logger.info("🔄 Initializing Universal Detection Engine...")
            universal_engine = UniversalDetectionEngine()
            logger.info("✅ Universal Detection Engine ready!")
        except Exception as e:
            logger.error(f"❌ Failed to initialize Universal Detection Engine: {e}")
            raise HTTPException(
                status_code=500,
                detail=f"Detection engine initialization failed: {str(e)}"
            )
    
    return universal_engine

@router.post("/universal-detect")
async def universal_detect(
    image: UploadFile = File(...),
    confidence_threshold: float = Form(0.5),
    enable_enhancement: bool = Form(True),
    return_crops: bool = Form(False),
    save_result: bool = Form(False)
):
    """
    🌟 UNIVERSAL DETECTION ENDPOINT
    
    Process any object through the complete multi-modal AI pipeline:
    - YOLO object detection
    - Specialized poster/brand detection  
    - CLIP/BLIP2 semantic analysis
    - OCR text extraction
    - Intelligent result fusion
    
    Args:
        image: Image file to analyze
        confidence_threshold: Minimum confidence for detections (0.1-1.0)
        enable_enhancement: Enable semantic enhancement with CLIP/BLIP2
        return_crops: Return cropped object images
        save_result: Save detection results to disk
    
    Returns:
        Comprehensive detection results with Claude-level accuracy
    """
    start_time = time.time()
    request_id = str(uuid.uuid4())
    
    try:
        # Input validation
        if not image.content_type.startswith('image/'):
            raise HTTPException(
                status_code=400,
                detail={
                    "error": "Invalid file type",
                    "message": "Only image files are supported",
                    "supported_types": ["image/jpeg", "image/png", "image/webp", "image/bmp"]
                }
            )
        
        if not (0.1 <= confidence_threshold <= 1.0):
            raise HTTPException(
                status_code=400,
                detail={
                    "error": "Invalid confidence threshold",
                    "message": "Confidence threshold must be between 0.1 and 1.0",
                    "provided": confidence_threshold
                }
            )
        
        logger.info(f"🎯 Processing universal detection request {request_id}")
        logger.info(f"📋 Parameters: confidence={confidence_threshold}, enhancement={enable_enhancement}, crops={return_crops}")
        
        # Get detection engine
        engine = await get_universal_engine()
        
        # Load and prepare image
        image_data = await image.read()
        pil_image = Image.open(io.BytesIO(image_data))
        
        # Convert to RGB if needed
        if pil_image.mode != 'RGB':
            pil_image = pil_image.convert('RGB')
        
        logger.info(f"📸 Image loaded: {pil_image.size[0]}x{pil_image.size[1]} ({pil_image.mode})")
        
        # Process through universal detection pipeline
        detection_results = await engine.process_image(
            image=pil_image,
            confidence_threshold=confidence_threshold,
            enable_enhancement=enable_enhancement,
            return_crops=return_crops
        )
        
        # Calculate processing time
        total_time = (time.time() - start_time) * 1000
        detection_results["total_processing_time_ms"] = total_time
        detection_results["request_id"] = request_id
        
        # Save results if requested
        if save_result:
            try:
                await _save_detection_results(request_id, detection_results, pil_image)
                detection_results["result_saved"] = True
                detection_results["save_path"] = f"outputs/{request_id}.json"
            except Exception as e:
                logger.warning(f"⚠️ Failed to save results: {e}")
                detection_results["result_saved"] = False
        
        # Log success
        detections_count = len(detection_results.get("detections", []))
        avg_confidence = detection_results.get("summary", {}).get("avg_confidence", 0.0)
        
        logger.info(
            f"🎉 Universal detection completed for {request_id}: "
            f"{detections_count} objects, avg confidence: {avg_confidence:.2f}, "
            f"processing time: {total_time:.1f}ms"
        )
        
        # Add API metadata
        detection_results["api_info"] = {
            "endpoint": "universal-detect",
            "version": "1.0.0",
            "engine": "UniversalDetectionEngine",
            "timestamp": time.time(),
            "image_info": {
                "filename": image.filename,
                "content_type": image.content_type,
                "size_bytes": len(image_data)
            }
        }
        
        return JSONResponse(
            status_code=200,
            content=detection_results
        )
        
    except HTTPException:
        raise
    except Exception as e:
        error_time = (time.time() - start_time) * 1000
        logger.error(f"❌ Universal detection failed for {request_id}: {e}")
        
        return JSONResponse(
            status_code=500,
            content={
                "error": "Detection processing failed",
                "message": str(e),
                "request_id": request_id,
                "processing_time_ms": error_time,
                "detections": [],
                "success": False
            }
        )

@router.post("/claude-level-detect")
async def claude_level_detect(
    image: UploadFile = File(...),
    confidence_threshold: float = Form(0.3),
    detailed_analysis: bool = Form(True)
):
    """
    🧠 CLAUDE-LEVEL DETECTION
    
    Maximum accuracy detection with comprehensive semantic analysis.
    Equivalent to asking Claude "What do you see in this image?"
    
    Args:
        image: Image file to analyze
        confidence_threshold: Lower threshold for maximum recall
        detailed_analysis: Enable all analysis modules
    
    Returns:
        Comprehensive analysis with Claude-level understanding
    """
    start_time = time.time()
    request_id = str(uuid.uuid4())
    
    try:
        logger.info(f"🧠 Starting Claude-level detection for {request_id}")
        
        # Get detection engine
        engine = await get_universal_engine()
        
        # Load image
        image_data = await image.read()
        pil_image = Image.open(io.BytesIO(image_data))
        
        if pil_image.mode != 'RGB':
            pil_image = pil_image.convert('RGB')
        
        # Run comprehensive detection
        results = await engine.process_image(
            image=pil_image,
            confidence_threshold=confidence_threshold,
            enable_enhancement=detailed_analysis,
            return_crops=True  # Always return crops for detailed analysis
        )
        
        # Add Claude-level analysis metadata
        total_time = (time.time() - start_time) * 1000
        results["claude_analysis"] = {
            "analysis_type": "comprehensive",
            "semantic_enhancement": detailed_analysis,
            "processing_approach": "multi_modal_fusion",
            "accuracy_level": "claude_equivalent",
            "request_id": request_id,
            "processing_time_ms": total_time
        }
        
        # Generate natural language summary
        summary_text = _generate_natural_summary(results)
        results["natural_summary"] = summary_text
        
        logger.info(f"🧠 Claude-level detection completed for {request_id} in {total_time:.1f}ms")
        
        return JSONResponse(status_code=200, content=results)
        
    except Exception as e:
        logger.error(f"❌ Claude-level detection failed: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "error": "Claude-level detection failed",
                "message": str(e),
                "request_id": request_id
            }
        )

@router.get("/engine-status")
async def engine_status():
    """Get Universal Detection Engine status and performance metrics"""
    try:
        engine = await get_universal_engine()
        
        status_info = {
            "engine_status": "active",
            "initialization_time": time.time(),
            "performance_report": engine.get_performance_report(),
            "modules": engine._get_active_modules(),
            "capabilities": {
                "object_detection": True,
                "poster_detection": True,
                "semantic_analysis": engine.enable_semantic,
                "text_extraction": engine.enable_ocr,
                "parallel_processing": engine.parallel_processing
            },
            "device": engine.device,
            "version": "1.0.0"
        }
        
        return JSONResponse(status_code=200, content=status_info)
        
    except Exception as e:
        logger.error(f"❌ Failed to get engine status: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "engine_status": "error",
                "error": str(e),
                "message": "Failed to retrieve engine status"
            }
        )

async def _save_detection_results(request_id: str, results: dict, image: Image.Image):
    """Save detection results to disk"""
    try:
        # Create outputs directory
        outputs_dir = Path("outputs")
        outputs_dir.mkdir(exist_ok=True)
        
        # Save JSON results
        import json
        results_file = outputs_dir / f"{request_id}.json"
        
        # Make results JSON serializable
        serializable_results = _make_json_serializable(results)
        
        with open(results_file, 'w') as f:
            json.dump(serializable_results, f, indent=2)
        
        # Save original image
        image_file = outputs_dir / f"{request_id}_original.jpg"
        image.save(image_file, "JPEG", quality=95)
        
        logger.info(f"💾 Saved results to {results_file}")
        
    except Exception as e:
        logger.error(f"❌ Failed to save results: {e}")
        raise

def _make_json_serializable(obj):
    """Convert numpy arrays and other non-serializable objects to JSON-compatible format"""
    if isinstance(obj, dict):
        return {key: _make_json_serializable(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [_make_json_serializable(item) for item in obj]
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    else:
        return obj

def _generate_natural_summary(results: dict) -> str:
    """Generate natural language summary of detection results"""
    try:
        detections = results.get("detections", [])
        summary = results.get("summary", {})
        
        if not detections:
            return "I don't see any clear objects in this image that I can identify with confidence."
        
        # Count object types
        object_counts = {}
        for detection in detections:
            class_name = detection.get("class_name", "unknown")
            object_counts[class_name] = object_counts.get(class_name, 0) + 1
        
        # Generate natural description
        if len(object_counts) == 1:
            class_name, count = list(object_counts.items())[0]
            if count == 1:
                summary_text = f"I can see a {class_name} in this image."
            else:
                summary_text = f"I can see {count} {class_name}s in this image."
        else:
            items = []
            for class_name, count in object_counts.items():
                if count == 1:
                    items.append(f"a {class_name}")
                else:
                    items.append(f"{count} {class_name}s")
            
            if len(items) == 2:
                summary_text = f"I can see {items[0]} and {items[1]} in this image."
            else:
                summary_text = f"I can see {', '.join(items[:-1])}, and {items[-1]} in this image."
        
        # Add confidence information
        avg_confidence = summary.get("avg_confidence", 0.0)
        if avg_confidence > 0.8:
            confidence_desc = "with high confidence"
        elif avg_confidence > 0.6:
            confidence_desc = "with good confidence"
        else:
            confidence_desc = "with moderate confidence"
        
        summary_text += f" I identified these objects {confidence_desc}."
        
        # Add text information if available
        has_text = summary.get("has_text", False)
        if has_text:
            summary_text += " I also detected some text elements in the image."
        
        return summary_text
        
    except Exception as e:
        logger.warning(f"⚠️ Failed to generate natural summary: {e}")
        return "I processed the image and found several objects, but couldn't generate a detailed summary."