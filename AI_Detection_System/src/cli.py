#!/usr/bin/env python3
"""
Command Line Interface for AI Detection System
"""

import sys
import argparse
import asyncio
from pathlib import Path
import json
from typing import List

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from detection.detector import ObjectDetector, PosterDetector
from detection.models import DetectionType
from utils.image_processor import ImageProcessor
from utils.logger import setup_logger
from PIL import Image

logger = setup_logger(__name__)

class DetectionCLI:
    """Command line interface for detection system"""
    
    def __init__(self):
        self.object_detector = ObjectDetector()
        self.poster_detector = PosterDetector()
        self.image_processor = ImageProcessor()
    
    async def detect_single(
        self, 
        input_path: str, 
        output_path: str = None,
        detection_type: str = "objects",
        confidence: float = 0.5,
        save_annotated: bool = False
    ) -> dict:
        """Detect objects in a single image"""
        
        try:
            # Load image
            logger.info(f"📸 Loading image: {input_path}")
            image = Image.open(input_path)
            
            # Select detector
            if detection_type.lower() == "objects":
                detector = self.object_detector
            elif detection_type.lower() == "posters":
                detector = self.poster_detector
            else:
                raise ValueError(f"Unknown detection type: {detection_type}")
            
            # Perform detection
            logger.info(f"🔍 Running {detection_type} detection...")
            result = await detector.detect(image, confidence_threshold=confidence)
            
            # Save results
            if output_path:
                output_file = Path(output_path)
                output_file.parent.mkdir(parents=True, exist_ok=True)
                
                with open(output_file, 'w') as f:
                    json.dump(result.dict(), f, indent=2, default=str)
                
                logger.info(f"💾 Results saved to: {output_file}")
                
                # Save annotated image if requested
                if save_annotated:
                    annotated_image = await self.image_processor.draw_annotations(
                        image, result.detections
                    )
                    annotated_path = output_file.with_suffix('.jpg')
                    annotated_image.save(annotated_path)
                    logger.info(f"🖼️ Annotated image saved to: {annotated_path}")
            
            # Print summary
            logger.info(f"✅ Detection complete:")
            logger.info(f"   - Objects found: {len(result.detections)}")
            logger.info(f"   - Processing time: {result.processing_time_ms:.0f}ms")
            logger.info(f"   - Average confidence: {result.average_confidence:.2f}")
            
            return result.dict()
            
        except Exception as e:
            logger.error(f"❌ Detection failed: {e}")
            raise
    
    async def detect_batch(
        self,
        input_dir: str,
        output_dir: str = None,
        detection_type: str = "objects",
        confidence: float = 0.5,
        save_annotated: bool = False
    ) -> List[dict]:
        """Detect objects in a directory of images"""
        
        input_path = Path(input_dir)
        if not input_path.exists():
            raise FileNotFoundError(f"Input directory not found: {input_dir}")
        
        # Find image files
        image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp'}
        image_files = [
            f for f in input_path.iterdir() 
            if f.suffix.lower() in image_extensions
        ]
        
        if not image_files:
            logger.warning(f"⚠️ No image files found in {input_dir}")
            return []
        
        logger.info(f"📁 Processing {len(image_files)} images from {input_dir}")
        
        results = []
        output_path = Path(output_dir) if output_dir else None
        
        for i, image_file in enumerate(image_files, 1):
            logger.info(f"🔄 Processing {i}/{len(image_files)}: {image_file.name}")
            
            try:
                # Set output path for this image
                if output_path:
                    output_file = output_path / f"{image_file.stem}_result.json"
                else:
                    output_file = None
                
                # Detect objects
                result = await self.detect_single(
                    str(image_file),
                    str(output_file) if output_file else None,
                    detection_type,
                    confidence,
                    save_annotated
                )
                
                result['filename'] = image_file.name
                results.append(result)
                
            except Exception as e:
                logger.error(f"❌ Failed to process {image_file.name}: {e}")
                continue
        
        # Save batch summary
        if output_path and results:
            summary_file = output_path / "batch_summary.json"
            summary = {
                "total_images": len(image_files),
                "successful_detections": len(results),
                "total_objects": sum(len(r['detections']) for r in results),
                "average_processing_time": sum(r['processing_time_ms'] for r in results) / len(results),
                "results": results
            }
            
            with open(summary_file, 'w') as f:
                json.dump(summary, f, indent=2, default=str)
            
            logger.info(f"📊 Batch summary saved to: {summary_file}")
        
        logger.info(f"✅ Batch processing complete: {len(results)}/{len(image_files)} successful")
        return results

def main():
    """Main CLI function"""
    
    parser = argparse.ArgumentParser(
        description="AI Object & Poster Detection System CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Detect objects in single image
  python src/cli.py detect image.jpg --output results.json
  
  # Detect posters with custom confidence
  python src/cli.py detect image.jpg --type posters --confidence 0.7
  
  # Batch process directory
  python src/cli.py batch images/ --output results/
  
  # Save annotated images
  python src/cli.py detect image.jpg --annotate
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Single image detection
    detect_parser = subparsers.add_parser('detect', help='Detect objects in single image')
    detect_parser.add_argument('input', help='Input image file')
    detect_parser.add_argument('--output', '-o', help='Output JSON file')
    detect_parser.add_argument(
        '--type', '-t', 
        choices=['objects', 'posters'], 
        default='objects',
        help='Detection type (default: objects)'
    )
    detect_parser.add_argument(
        '--confidence', '-c',
        type=float,
        default=0.5,
        help='Confidence threshold (default: 0.5)'
    )
    detect_parser.add_argument(
        '--annotate', '-a',
        action='store_true',
        help='Save annotated image'
    )
    
    # Batch detection
    batch_parser = subparsers.add_parser('batch', help='Batch process directory of images')
    batch_parser.add_argument('input', help='Input directory')
    batch_parser.add_argument('--output', '-o', help='Output directory')
    batch_parser.add_argument(
        '--type', '-t',
        choices=['objects', 'posters'],
        default='objects', 
        help='Detection type (default: objects)'
    )
    batch_parser.add_argument(
        '--confidence', '-c',
        type=float,
        default=0.5,
        help='Confidence threshold (default: 0.5)'
    )
    batch_parser.add_argument(
        '--annotate', '-a',
        action='store_true',
        help='Save annotated images'
    )
    
    # Parse arguments
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Initialize CLI
    cli = DetectionCLI()
    
    try:
        if args.command == 'detect':
            # Single image detection
            result = asyncio.run(cli.detect_single(
                args.input,
                args.output,
                args.type,
                args.confidence,
                args.annotate
            ))
            
            if not args.output:
                # Print results to stdout
                print(json.dumps(result, indent=2, default=str))
                
        elif args.command == 'batch':
            # Batch detection
            results = asyncio.run(cli.detect_batch(
                args.input,
                args.output,
                args.type,
                args.confidence,
                args.annotate
            ))
            
            if not args.output:
                # Print summary to stdout
                summary = {
                    "total_images": len(results),
                    "total_objects": sum(len(r['detections']) for r in results),
                    "results": results
                }
                print(json.dumps(summary, indent=2, default=str))
        
    except KeyboardInterrupt:
        logger.info("🛑 Detection interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"❌ CLI error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()