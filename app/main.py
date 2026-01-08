"""
WhatsApp Business Bot Platform
Main FastAPI application entry point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.webhook import router as webhook_router
from app.core.config import settings
from app.core.logger import setup_logger
from app.middleware.rate_limit import RateLimitMiddleware

# Setup logger with proper configuration
logger = setup_logger(settings.LOG_LEVEL)

# Application startup logging (no sensitive data)
logger.info("Starting WhatsApp Business Bot Platform")
logger.info(f"Debug mode: {settings.DEBUG}")
logger.info(f"Log level: {settings.LOG_LEVEL}")

app = FastAPI(
    title="WhatsApp Business Bot Platform",
    description="Production-ready WhatsApp Business Bot for Gate Star",
    version="1.0.0",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rate limiting middleware (production)
if not settings.DEBUG:
    app.add_middleware(RateLimitMiddleware, calls=100, period=60)
    logger.info("Rate limiting enabled for production")

# Include routers
app.include_router(webhook_router, prefix="/webhook", tags=["webhook"])

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "active", 
        "service": "WhatsApp Business Bot Platform",
        "version": "1.0.0",
        "company": "Gate Star"
    }

@app.get("/health")
async def health_check():
    """
    Health check for monitoring
    Note: Does not expose sensitive configuration data
    """
    return {
        "status": "healthy", 
        "version": "1.0.0",
        "graph_api_version": settings.GRAPH_API_VERSION,
        "webhook_security": "enabled" if settings.WEBHOOK_SECRET else "disabled"
    }

@app.on_event("startup")
async def startup_event():
    """Application startup event"""
    logger.info("WhatsApp Business Bot Platform started successfully")
    logger.info(f"Using Graph API version: {settings.GRAPH_API_VERSION}")
    logger.info("Ready to receive WhatsApp messages")
    
    # Security status logging
    if settings.WEBHOOK_SECRET:
        logger.info("Webhook signature verification: ENABLED")
    else:
        logger.warning("Webhook signature verification: DISABLED - consider enabling for production")

@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event"""
    logger.info("WhatsApp Business Bot Platform shutting down")

if __name__ == "__main__":
    import uvicorn
    logger.info("Starting development server")
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )