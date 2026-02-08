#!/usr/bin/env python3
"""
Download and setup pre-trained models
"""

import os
import sys
from pathlib import Path
import urllib.request
from tqdm import tqdm

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from utils.logger import setup_logger

logger = setup_logger(__name__)

# Model URLs and info
MODELS = {
    "yolov8n.pt": {
        "url": "https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt",
        "description": "YOLOv8 Nano - General object detection",
        "size_mb": 6.2
    },
    "yolov8s.pt": {
        "url": "https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8s.pt", 
        "description": "YOLOv8 Small - General object detection",
        "size_mb": 21.5
    },
    "yolov8m.pt": {
        "url": "https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8m.pt",
        "description": "YOLOv8 Medium - General object detection", 
        "size_mb": 49.7
    }
}

class DownloadProgress:
    """Progress bar for downloads"""
    
    def __init__(self, total_size):
        self.pbar = tqdm(total=total_size, unit='B', unit_scale=True, desc="Downloading")
    
    def update(self, block_size):
        self.pbar.update(block_size)
    
    def close(self):
        self.pbar.close()

def download_file(url: str, filepath: Path, description: str = "") -> bool:
    """Download a file with progress bar"""
    try:
        logger.info(f"📥 Downloading {description or filepath.name}...")
        
        # Get file size
        req = urllib.request.Request(url, method='HEAD')
        response = urllib.request.urlopen(req)
        total_size = int(response.headers.get('Content-Length', 0))
        
        # Setup progress bar
        progress = DownloadProgress(total_size)
        
        def progress_hook(block_num, block_size, total_size):
            progress.update(block_size)
        
        # Download file
        urllib.request.urlretrieve(url, filepath, progress_hook)
        progress.close()
        
        logger.info(f"✅ Downloaded {filepath.name} ({filepath.stat().st_size / 1024 / 1024:.1f} MB)")
        return True
        
    except Exception as e:
        logger.error(f"❌ Failed to download {filepath.name}: {e}")
        if filepath.exists():
            filepath.unlink()
        return False

def verify_model(filepath: Path) -> bool:
    """Verify downloaded model file"""
    try:
        if not filepath.exists():
            return False
        
        # Basic size check
        size_mb = filepath.stat().st_size / 1024 / 1024
        if size_mb < 1:  # Model should be at least 1MB
            logger.warning(f"⚠️ Model file {filepath.name} seems too small ({size_mb:.1f} MB)")
            return False
        
        # Try to load with torch (if available)
        try:
            import torch
            model_data = torch.load(filepath, map_location='cpu')
            if isinstance(model_data, dict) and 'model' in model_data:
                logger.info(f"✅ Model {filepath.name} verified successfully")
                return True
        except ImportError:
            logger.info(f"✅ Model {filepath.name} downloaded (torch not available for verification)")
            return True
        except Exception as e:
            logger.warning(f"⚠️ Model verification failed for {filepath.name}: {e}")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Failed to verify {filepath.name}: {e}")
        return False

def download_models(models_to_download: list = None) -> bool:
    """Download specified models or all available models"""
    
    # Create models directory
    models_dir = Path("models")
    models_dir.mkdir(exist_ok=True)
    
    if models_to_download is None:
        models_to_download = ["yolov8n.pt"]  # Download nano by default
    
    success_count = 0
    total_count = len(models_to_download)
    
    logger.info(f"🚀 Starting download of {total_count} model(s)...")
    
    for model_name in models_to_download:
        if model_name not in MODELS:
            logger.error(f"❌ Unknown model: {model_name}")
            continue
        
        model_info = MODELS[model_name]
        model_path = models_dir / model_name
        
        # Skip if already exists and verified
        if model_path.exists() and verify_model(model_path):
            logger.info(f"✅ Model {model_name} already exists and verified")
            success_count += 1
            continue
        
        # Download model
        logger.info(f"📦 {model_info['description']} (~{model_info['size_mb']} MB)")
        
        if download_file(model_info['url'], model_path, model_info['description']):
            if verify_model(model_path):
                success_count += 1
            else:
                logger.error(f"❌ Model {model_name} verification failed")
        else:
            logger.error(f"❌ Failed to download {model_name}")
    
    logger.info(f"📊 Download complete: {success_count}/{total_count} models successful")
    return success_count == total_count

def create_model_info():
    """Create model information file"""
    models_dir = Path("models")
    models_dir.mkdir(exist_ok=True)
    
    info_file = models_dir / "README.md"
    
    content = """# AI Detection Models

This directory contains pre-trained models for the AI Detection System.

## Available Models

### Object Detection Models

#### YOLOv8 Nano (yolov8n.pt)
- **Size**: ~6.2 MB
- **Speed**: Fastest
- **Accuracy**: Good
- **Use Case**: Real-time detection, mobile/edge devices
- **Classes**: 80 COCO classes (person, car, dog, etc.)

#### YOLOv8 Small (yolov8s.pt) 
- **Size**: ~21.5 MB
- **Speed**: Fast
- **Accuracy**: Better
- **Use Case**: General purpose detection
- **Classes**: 80 COCO classes

#### YOLOv8 Medium (yolov8m.pt)
- **Size**: ~49.7 MB  
- **Speed**: Medium
- **Accuracy**: Best
- **Use Case**: High accuracy requirements
- **Classes**: 80 COCO classes

### Poster Detection Models

#### Poster YOLO (poster_yolo.pt)
- **Size**: Custom trained
- **Purpose**: Specialized poster and advertisement detection
- **Classes**: poster, advertisement, text_region, logo

## Model Usage

Models are automatically loaded by the detection system based on configuration settings.

### Configuration

Edit `config/settings.yaml` to configure which models to use:

```yaml
detection:
  models:
    object_detector:
      path: "models/yolov8n.pt"
    poster_detector:
      path: "models/poster_yolo.pt"
```

### Custom Models

To use custom models:

1. Place your model file in this directory
2. Update the configuration file
3. Ensure the model is compatible with YOLO format

## Downloading Models

Run the download script to get pre-trained models:

```bash
python scripts/download_models.py
```

## Model Performance

| Model | Size | Speed (ms) | mAP50 | mAP50-95 |
|-------|------|------------|-------|----------|
| YOLOv8n | 6.2MB | 150 | 37.3 | 52.3 |
| YOLOv8s | 21.5MB | 200 | 44.9 | 61.8 |
| YOLOv8m | 49.7MB | 350 | 50.2 | 67.2 |

*Benchmarks on COCO validation set*
"""
    
    with open(info_file, 'w') as f:
        f.write(content)
    
    logger.info(f"📝 Created model information file: {info_file}")

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Download AI detection models")
    parser.add_argument(
        "--models", 
        nargs="+", 
        choices=list(MODELS.keys()),
        default=["yolov8n.pt"],
        help="Models to download"
    )
    parser.add_argument(
        "--all", 
        action="store_true",
        help="Download all available models"
    )
    
    args = parser.parse_args()
    
    models_to_download = list(MODELS.keys()) if args.all else args.models
    
    logger.info("🤖 AI Detection System - Model Downloader")
    logger.info("=" * 50)
    
    # Create model info
    create_model_info()
    
    # Download models
    success = download_models(models_to_download)
    
    if success:
        logger.info("🎉 All models downloaded successfully!")
        logger.info("You can now run the detection system with: python src/main.py")
    else:
        logger.error("❌ Some models failed to download")
        sys.exit(1)

if __name__ == "__main__":
    main()