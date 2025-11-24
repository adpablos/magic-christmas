"""Main FastAPI application."""

import logging
import logging.config
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.core.config import settings


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Application lifespan manager (startup and shutdown)."""
    # --- Startup ---
    # Configure unified logging for all loggers
    log_level_name = settings.log_level.upper()
    log_level = getattr(logging, log_level_name, logging.INFO)

    logging.config.dictConfig({
        'version': 1,
        'disable_existing_loggers': False,
        'formatters': {
            'default': {
                'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                'datefmt': '%Y-%m-%d %H:%M:%S',
            },
        },
        'handlers': {
            'default': {
                'formatter': 'default',
                'class': 'logging.StreamHandler',
                'stream': 'ext://sys.stdout',
            },
        },
        'root': {
            'level': log_level,
            'handlers': ['default'],
        },
        'loggers': {
            'uvicorn': {'level': log_level, 'handlers': ['default'], 'propagate': False},
            'uvicorn.access': {'level': 'WARNING', 'handlers': ['default'], 'propagate': False},
            'uvicorn.error': {'level': log_level, 'handlers': ['default'], 'propagate': False},
            'httpx': {'level': 'WARNING', 'handlers': ['default'], 'propagate': False},  # Suppress INFO logs
        },
    })

    print("🎄 MagicMessage API starting up...")
    print(f"Environment: {settings.environment}")
    print(f"Debug mode: {settings.debug}")
    print(f"Log level: {settings.log_level}")
    print()

    # Validate configuration
    config_warnings = []

    # Check HeyGen photo avatar ID
    if (not settings.heygen_talking_photo_id_santa or
            settings.heygen_talking_photo_id_santa == "default_santa_avatar"):
        config_warnings.append(
            "⚠️  HEYGEN_TALKING_PHOTO_ID_SANTA not configured - "
            "use /api/list-avatar-groups to find your photo avatars"
        )

    # Check S3 configuration (optional)
    if not settings.aws_access_key_id or not settings.aws_secret_access_key:
        print("ℹ️  S3 storage not configured - audio will be served from local backend")
    else:
        print(f"✓ S3 configured: {settings.aws_bucket_name} ({settings.aws_region})")

    # Check ElevenLabs
    if settings.elevenlabs_api_key:
        print("✓ ElevenLabs API key configured")
    else:
        config_warnings.append("❌ ELEVENLABS_API_KEY missing - text-to-speech will fail")

    # Check HeyGen
    if settings.heygen_api_key:
        print("✓ HeyGen API key configured")
    else:
        config_warnings.append("❌ HEYGEN_API_KEY missing - video generation will fail")

    # Print warnings
    if config_warnings:
        print("\n⚠️  Configuration Warnings:")
        for warning in config_warnings:
            print(f"  {warning}")
        print()

    yield

    # --- Shutdown ---
    print("🎄 MagicMessage API shutting down...")


# Create FastAPI application
app = FastAPI(
    title="MagicMessage API",
    description="AI-powered personalized Christmas video messages",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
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
