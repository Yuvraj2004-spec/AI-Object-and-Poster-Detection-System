"""
AI Object & Poster Detection System
Main application entry point
"""

import asyncio
import uvicorn
from pathlib import Path
import sys

# Add src to Python path
sys.path.append(str(Path(__file__).parent))

from api.app import create_app
from utils.logger import setup_logger
from config.settings import Settings

logger = setup_logger(__name__)

def main():
    """Main application entry point"""
    try:
        # Initialize settings
        settings = Settings()
        
        # Create FastAPI app
        app = create_app()
        
        logger.info("🚀 Starting AI Detection System...")
        logger.info(f"📊 Models directory: {settings.MODELS_DIR}")
        logger.info(f"🌐 Server starting on http://{settings.HOST}:{settings.PORT}")
        
        # Run the application
        uvicorn.run(
            app,
            host=settings.HOST,
            port=settings.PORT,
            reload=settings.DEBUG,
            log_level="info" if not settings.DEBUG else "debug"
        )
        
    except Exception as e:
        logger.error(f"❌ Failed to start application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()