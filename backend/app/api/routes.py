"""API route handlers for video generation."""

import uuid
import asyncio
from typing import Dict
from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.models.video import (
    VideoRequest,
    VideoResponse,
    VideoStatus,
    VideoStatusResponse
)
from app.services import (
    ScriptGenerator,
    ElevenLabsService,
    HeyGenService,
    StorageService
)

router = APIRouter()

# In-memory job storage (in production, use Redis or a database)
jobs: Dict[str, Dict] = {}


async def process_video_generation(job_id: str, request: VideoRequest):
    """
    Background task to process video generation.

    Args:
        job_id: Unique job identifier
        request: Video generation request
    """
    try:
        # Update status to processing
        jobs[job_id]["status"] = VideoStatus.PROCESSING
        jobs[job_id]["progress"] = 10

        # Step 1: Generate script
        script_generator = ScriptGenerator()
        script = script_generator.generate_script(request)
        jobs[job_id]["script"] = script
        jobs[job_id]["progress"] = 20

        # Step 2: Generate audio with ElevenLabs
        elevenlabs = ElevenLabsService()
        audio_bytes = await elevenlabs.generate_audio(
            text=script,
            character=request.character
        )
        jobs[job_id]["progress"] = 50

        # Step 3: Upload audio to temporary storage (or use a temp URL)
        storage = StorageService()
        audio_filename = f"audio/{job_id}.mp3"

        # Upload audio to S3 or save locally
        audio_url = await storage.upload_bytes(
            file_bytes=audio_bytes,
            object_name=audio_filename,
            content_type="audio/mpeg"
        )

        # If S3 is not configured, we'd need a different approach
        # For now, we'll simulate with a placeholder
        if not audio_url:
            audio_url = f"https://temp-storage.example.com/{audio_filename}"

        jobs[job_id]["audio_url"] = audio_url
        jobs[job_id]["progress"] = 60

        # Step 4: Generate video with HeyGen
        heygen = HeyGenService()
        heygen_job_id = await heygen.create_video(
            audio_url=audio_url,
            character=request.character,
            script_text=script
        )
        jobs[job_id]["heygen_job_id"] = heygen_job_id
        jobs[job_id]["progress"] = 70

        # Step 5: Wait for HeyGen video to be ready
        video_url = await heygen.wait_for_video(heygen_job_id, max_wait_seconds=120)

        if video_url:
            jobs[job_id]["status"] = VideoStatus.DONE
            jobs[job_id]["video_url"] = video_url
            jobs[job_id]["progress"] = 100
        else:
            jobs[job_id]["status"] = VideoStatus.ERROR
            jobs[job_id]["error"] = "Video generation timeout or failed"

    except Exception as e:
        jobs[job_id]["status"] = VideoStatus.ERROR
        jobs[job_id]["error"] = str(e)


@router.post("/generate-video", response_model=VideoResponse)
async def generate_video(
    request: VideoRequest,
    background_tasks: BackgroundTasks
):
    """
    Initiate video generation process.

    This endpoint starts the video generation process and returns a job ID
    that can be used to check the status.

    Args:
        request: Video generation request with child details
        background_tasks: FastAPI background tasks

    Returns:
        VideoResponse with job_id and initial status
    """
    job_id = str(uuid.uuid4())

    # Initialize job status
    jobs[job_id] = {
        "status": VideoStatus.PENDING,
        "progress": 0,
        "request": request.model_dump(),
        "created_at": asyncio.get_event_loop().time()
    }

    # Start background processing
    background_tasks.add_task(process_video_generation, job_id, request)

    return VideoResponse(
        job_id=job_id,
        status=VideoStatus.PENDING,
        message="Video generation started successfully"
    )


@router.get("/video-status/{job_id}", response_model=VideoStatusResponse)
async def get_video_status(job_id: str):
    """
    Check the status of a video generation job.

    Args:
        job_id: The unique job identifier

    Returns:
        VideoStatusResponse with current status and video URL if ready

    Raises:
        HTTPException: If job_id is not found
    """
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")

    job = jobs[job_id]

    return VideoStatusResponse(
        job_id=job_id,
        status=job["status"],
        video_url=job.get("video_url"),
        error=job.get("error"),
        progress=job.get("progress", 0)
    )


@router.get("/health")
async def health_check():
    """
    Health check endpoint.

    Returns:
        Dictionary with health status
    """
    return {
        "status": "healthy",
        "service": "magicmessage-api",
        "version": "1.0.0"
    }
