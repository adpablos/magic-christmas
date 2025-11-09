"""Main FastAPI application."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.core.config import settings

# Create FastAPI application
app = FastAPI(
    title="MagicMessage API",
    description="AI-powered personalized Christmas video messages",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api", tags=["videos"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "MagicMessage API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }


@app.on_event("startup")
async def startup_event():
    """Application startup event."""
    print("🎄 MagicMessage API starting up...")
    print(f"Environment: {settings.environment}")
    print(f"Debug mode: {settings.debug}")


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event."""
    print("🎄 MagicMessage API shutting down...")
