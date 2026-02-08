"""
File upload and management routes
"""

from fastapi import APIRouter, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from pathlib import Path
import uuid
import shutil
from typing import List

from utils.logger import setup_logger
from config.settings import Settings

router = APIRouter()
logger = setup_logger(__name__)

ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload a single image file"""
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        file_extension = Path(file.filename).suffix.lower()
        if file_extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400, 
                detail=f"File type not allowed. Supported: {', '.join(ALLOWED_EXTENSIONS)}"
            )
        
        # Check file size
        content = await file.read()
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="File too large (max 10MB)")
        
        # Generate unique filename
        file_id = str(uuid.uuid4())
        filename = f"{file_id}{file_extension}"
        
        # Save file
        upload_dir = Path("data/images/uploads")
        upload_dir.mkdir(parents=True, exist_ok=True)
        
        file_path = upload_dir / filename
        with open(file_path, "wb") as buffer:
            buffer.write(content)
        
        logger.info(f"📁 File uploaded: {filename}")
        
        return JSONResponse(content={
            "file_id": file_id,
            "filename": filename,
            "original_name": file.filename,
            "size_bytes": len(content),
            "upload_path": str(file_path)
        })
        
    except Exception as e:
        logger.error(f"❌ Upload failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/upload/batch")
async def upload_multiple_files(files: List[UploadFile] = File(...)):
    """Upload multiple image files"""
    try:
        if len(files) > 20:  # Limit batch size
            raise HTTPException(status_code=400, detail="Maximum 20 files per batch")
        
        results = []
        upload_dir = Path("data/images/uploads")
        upload_dir.mkdir(parents=True, exist_ok=True)
        
        for file in files:
            try:
                # Validate file
                if not file.filename:
                    continue
                
                file_extension = Path(file.filename).suffix.lower()
                if file_extension not in ALLOWED_EXTENSIONS:
                    results.append({
                        "filename": file.filename,
                        "status": "error",
                        "error": "File type not allowed"
                    })
                    continue
                
                # Check file size
                content = await file.read()
                if len(content) > MAX_FILE_SIZE:
                    results.append({
                        "filename": file.filename,
                        "status": "error", 
                        "error": "File too large"
                    })
                    continue
                
                # Save file
                file_id = str(uuid.uuid4())
                filename = f"{file_id}{file_extension}"
                file_path = upload_dir / filename
                
                with open(file_path, "wb") as buffer:
                    buffer.write(content)
                
                results.append({
                    "filename": file.filename,
                    "status": "success",
                    "file_id": file_id,
                    "size_bytes": len(content)
                })
                
            except Exception as e:
                results.append({
                    "filename": file.filename,
                    "status": "error",
                    "error": str(e)
                })
        
        successful_uploads = len([r for r in results if r["status"] == "success"])
        logger.info(f"📁 Batch upload: {successful_uploads}/{len(files)} files uploaded")
        
        return JSONResponse(content={
            "total_files": len(files),
            "successful_uploads": successful_uploads,
            "results": results
        })
        
    except Exception as e:
        logger.error(f"❌ Batch upload failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/upload/history")
async def get_upload_history(limit: int = 20):
    """Get recent upload history"""
    try:
        upload_dir = Path("data/images/uploads")
        if not upload_dir.exists():
            return JSONResponse(content={"uploads": []})
        
        files = list(upload_dir.glob("*"))
        files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        
        history = []
        for file_path in files[:limit]:
            stat = file_path.stat()
            history.append({
                "filename": file_path.name,
                "size_bytes": stat.st_size,
                "upload_time": stat.st_mtime,
                "file_path": str(file_path)
            })
        
        return JSONResponse(content={"uploads": history})
        
    except Exception as e:
        logger.error(f"❌ Failed to get upload history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/upload/{file_id}")
async def delete_uploaded_file(file_id: str):
    """Delete an uploaded file"""
    try:
        upload_dir = Path("data/images/uploads")
        
        # Find file with matching ID
        matching_files = list(upload_dir.glob(f"{file_id}.*"))
        
        if not matching_files:
            raise HTTPException(status_code=404, detail="File not found")
        
        file_path = matching_files[0]
        file_path.unlink()
        
        logger.info(f"🗑️ File deleted: {file_path.name}")
        
        return JSONResponse(content={
            "status": "deleted",
            "file_id": file_id,
            "filename": file_path.name
        })
        
    except Exception as e:
        logger.error(f"❌ Delete failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))