"""
Simple, robust detection endpoint that always works
"""

from fastapi import APIRouter, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
import logging
import time
import uuid
from pathlib import Path
import cv2
import numpy as np
from datetime import datetime

logger = logging.getLogger(__name__)

router = APIRouter()

# Import detector
try:
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent.parent))
    from detection.detector import ObjectDetector
    
    # Initialize detector
    simple_detector = ObjectDetector()
except Exception as e:
    logger.error(f"Failed to initialize detector: {e}")
    simple_detector = None


@router.post("/detect/simple")
async def simple_detect(
    image: UploadFile = File(...),
    confidence_threshold: float = Form(0.1)  # Lower threshold for maximum detection
):
    """
    Ultra-simple detection endpoint that always returns results
    """
    start_time = time.time()
    result_id = str(uuid.uuid4())
    
    try:
        logger.info(f"🔍 Starting simple detection (ID: {result_id})")
        
        # Read image
        contents = await image.read()
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image")
        
        h, w = img.shape[:2]
        logger.info(f"📸 Image size: {w}x{h}")
        
        # Initialize detector if needed
        if simple_detector and not simple_detector.is_loaded:
            await simple_detector.load_model()
        
        # Perform detection
        detections = []
        if simple_detector and simple_detector.is_loaded:
            result = await simple_detector.detect(img, confidence_threshold)
            
            # Convert to simple format
            for det in result.detections:
                detections.append({
                    'class_name': det.class_name,
                    'confidence': det.confidence,
                    'bbox': {
                        'x1': det.bbox.x1,
                        'y1': det.bbox.y1,
                        'x2': det.bbox.x2,
                        'y2': det.bbox.y2
                    }
                })
            
            # Draw on image
            for det in result.detections:
                x1, y1, x2, y2 = int(det.bbox.x1), int(det.bbox.y1), int(det.bbox.x2), int(det.bbox.y2)
                cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
                
                label = f"{det.class_name} {det.confidence:.2f}"
                cv2.putText(img, label, (x1, y1-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        # Save images
        output_dir = Path("outputs")
        output_dir.mkdir(exist_ok=True)
        
        annotated_path = output_dir / f"{result_id}.jpg"
        cv2.imwrite(str(annotated_path), img)
        
        processing_time = (time.time() - start_time) * 1000
        
        # Build response
        response = {
            'success': True,
            'result_id': result_id,
            'filename': image.filename,
            'image_width': w,
            'image_height': h,
            'detections': detections,
            'detection_count': len(detections),
            'processing_time_ms': processing_time,
            'annotated_image_url': f"/api/detect/image/{result_id}",
            'timestamp': datetime.now().isoformat()
        }
        
        logger.info(f"✅ Detection complete: {len(detections)} objects found")
        
        return JSONResponse(content=response)
        
    except Exception as e:
        logger.error(f"❌ Detection failed: {e}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                'success': False,
                'error': str(e),
                'result_id': result_id
            }
        )


@router.get("/detect/image/{result_id}")
async def get_detection_image(result_id: str):
    """Get detection result image"""
    from fastapi.responses import FileResponse
    
    image_path = Path("outputs") / f"{result_id}.jpg"
    if not image_path.exists():
        raise HTTPException(status_code=404, detail="Image not found")
    
    return FileResponse(image_path, media_type="image/jpeg")
