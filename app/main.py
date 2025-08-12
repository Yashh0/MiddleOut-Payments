from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app.config import settings
from app.db import get_db, init_db
from app.routes import payment_mappings, customers

# Create FastAPI app
app = FastAPI(
    title=settings.api_title,
    description=settings.api_description,
    version=settings.api_version,
    debug=settings.debug
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(payment_mappings.router, prefix="/api/v1")
app.include_router(customers.router, prefix="/api/v1")

# Root health check route
@app.get("/")
async def root():
    """Root endpoint with health check"""
    return {
        "message": "Payment Mapping API is running!",
        "version": settings.api_version,
        "status": "healthy"
    }

# Health check endpoint
@app.get("/health")
async def health_check(db: Session = Depends(get_db)):
    """Health check endpoint with database connectivity test"""
    try:
        # Test database connection
        db.execute("SELECT 1")
        return {
            "status": "healthy",
            "database": "connected",
            "version": settings.api_version
        }
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"Database connection failed: {str(e)}"
        )

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    init_db()
    print(f"🚀 {settings.api_title} v{settings.api_version} started successfully!")
    print(f"📊 Debug mode: {settings.debug}")
    print(f"🌐 CORS origins: {settings.cors_origins}")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    from app.db import close_db
    close_db()
    print("🛑 Application shutdown complete")

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler for unhandled errors"""
    if settings.debug:
        raise exc
    else:
        return {
            "error": "Internal server error",
            "message": "An unexpected error occurred"
        }
