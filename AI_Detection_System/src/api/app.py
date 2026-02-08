"""
FastAPI application setup and configuration
"""

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

from .routes import detection, health, upload, high_accuracy, simple_detect, ultra_detect
from utils.logger import setup_logger
from config.settings import Settings

logger = setup_logger(__name__)

def create_app() -> FastAPI:
    """Create and configure FastAPI application"""
    
    settings = Settings()
    
    app = FastAPI(
        title="AI Object & Poster Detection System",
        description="Professional AI-powered detection system for objects and posters",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc"
    )
    
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Static files
    web_dir = Path(__file__).parent.parent.parent / "web"
    if web_dir.exists():
        app.mount("/static", StaticFiles(directory=str(web_dir / "static")), name="static")
    
    # Templates
    templates_dir = web_dir / "templates"
    if templates_dir.exists():
        templates = Jinja2Templates(directory=str(templates_dir))
        
        @app.get("/")
        async def home(request: Request):
            return templates.TemplateResponse("index.html", {"request": request})
    
    # Include routers
    app.include_router(health.router, prefix="/api", tags=["Health"])
    app.include_router(simple_detect.router, prefix="/api", tags=["Simple Detection"])
    app.include_router(ultra_detect.router, prefix="/api", tags=["ULTRA Detection"])
    app.include_router(detection.router, prefix="/api", tags=["Detection"])
    app.include_router(high_accuracy.router, prefix="/api", tags=["High-Accuracy Detection"])
    app.include_router(upload.router, prefix="/api", tags=["Upload"])
    
    # NEW: Universal Detection with Fusion Engine
    try:
        from .routes import universal_detection
        app.include_router(universal_detection.router, prefix="/api", tags=["Universal Detection"])
        logger.info("✅ Universal Detection routes loaded")
    except ImportError as e:
        logger.warning(f"⚠️ Universal Detection routes not available: {e}")
    
    @app.on_event("startup")
    async def startup_event():
        logger.info("🔥 AI Detection System starting...")
        
        # Load detection models on startup
        try:
            from .routes.detection import object_detector, poster_detector
            
            logger.info("📦 Loading object detection model...")
            obj_loaded = await object_detector.load_model()
            if obj_loaded:
                logger.info("✅ Object detector loaded successfully!")
            else:
                logger.warning("⚠️ Object detector failed to load - will retry on first request")
            
            logger.info("📦 Loading poster detection model...")
            poster_loaded = await poster_detector.load_model()
            if poster_loaded:
                logger.info("✅ Poster detector loaded successfully!")
            else:
                logger.warning("⚠️ Poster detector failed to load - will retry on first request")
            
            # Log real-world data statistics
            try:
                from detection.realworld_training_data import realworld_data
                stats = realworld_data.get_database_stats()
                logger.info("🌐 Real-World Training Data Statistics:")
                logger.info(f"   📊 Total Vehicles: {stats['total_vehicles']}")
                logger.info(f"   🛍️ Total Products: {stats['total_products']}")
                logger.info(f"   🇮🇳 Indian Brands: {stats['indian_brands']}")
                logger.info(f"   ⚡ Electric Vehicles: {stats['electric_vehicles']}")
                logger.info(f"   📂 Product Categories: {stats['product_categories']}")
                logger.info(f"   🏢 Brands Tracked: {stats['total_brands_tracked']}")
                logger.info("   💾 Data Sources: CarDekho.com & Amazon.in")
            except Exception as e:
                logger.warning(f"Real-world data stats unavailable: {e}")
                
        except Exception as e:
            logger.error(f"❌ Error loading models on startup: {e}")
            logger.info("ℹ️ Models will be loaded on first request")
        
        logger.info("🔥 AI Detection System started successfully!")
    
    @app.on_event("shutdown")
    async def shutdown_event():
        logger.info("🛑 AI Detection System shutting down...")
    
    return app