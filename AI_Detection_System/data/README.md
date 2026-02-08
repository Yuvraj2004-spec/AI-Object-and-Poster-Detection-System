# Sample Data

This directory contains sample images and annotations for testing and demonstration.

## Structure

```
data/
├── images/
│   ├── samples/          # Sample images for testing
│   ├── uploads/          # User uploaded images
│   └── processed/        # Processed images
└── annotations/
    ├── coco/            # COCO format annotations
    ├── yolo/            # YOLO format annotations
    └── custom/          # Custom annotations
```

## Sample Images

Add sample images to `images/samples/` for testing the detection system.

Supported formats:
- JPEG (.jpg, .jpeg)
- PNG (.png)
- BMP (.bmp)
- TIFF (.tiff, .tif)
- WebP (.webp)

## Annotations

Annotations can be in various formats:

### YOLO Format
```
class_id center_x center_y width height
```

### COCO Format
```json
{
  "images": [...],
  "annotations": [...],
  "categories": [...]
}
```

## Usage

1. Place test images in `images/samples/`
2. Run detection: `python src/main.py`
3. Upload images via web interface at http://localhost:8000
4. Check results in `../outputs/`