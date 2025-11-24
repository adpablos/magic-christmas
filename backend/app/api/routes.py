"""API route handlers for video generation."""

# pylint: disable=too-many-lines
import base64
import hmac
import logging
import uuid
from pathlib import Path
from typing import Any

import aiofiles
import httpx
from fastapi import APIRouter, BackgroundTasks, HTTPException, Request
from fastapi.responses import FileResponse

from app.core.config import settings
from app.models.video import Character, JobDetailResponse, VideoRequest, VideoResponse, VideoStatus, VideoStatusResponse
from app.services import ElevenLabsService, HeyGenService, StorageService
from app.services.email_service import EmailService
from app.services.script_generator import ScriptGenerator
from app.services.supabase_service import SupabaseService

logger = logging.getLogger(__name__)

# Create local audio storage directory
AUDIO_DIR = Path("/tmp/magicmessage/audio")
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

router = APIRouter()

STATUS_MAP = {
    "pending": VideoStatus.PENDING,
    "processing": VideoStatus.PROCESSING,
    "completed": VideoStatus.DONE,
    "failed": VideoStatus.ERROR
}


def map_job_status(db_status: str | None) -> VideoStatus:
    """Convert database status string to API enum."""
    if not db_status:
        return VideoStatus.PENDING
    return STATUS_MAP.get(db_status.lower(), VideoStatus.PENDING)


async def process_video_generation(job_id: str, request: VideoRequest):
    """
    Background task to process video generation.

    Uses webhook-based approach: starts video generation with callback_id,
    then waits for HeyGen webhook to notify completion.

    Args:
        job_id: Unique job identifier
        request: Video generation request
    """
    # pylint: disable=too-many-locals,too-many-statements
    supabase = SupabaseService()

    try:
        logger.info("[%s] Video generation started", job_id)

        # Update status to processing
        await supabase.update_job_status(job_id, "processing")

        # Step 1: Generate script with OpenAI
        logger.debug("[%s] Generating script with GPT-4o mini...", job_id)
        script_generator = ScriptGenerator()
        script = await script_generator.generate_script(
            character=request.character,
            name=request.name,
            age=request.age,
            achievement=request.achievement,
            wish=request.wish,
            tone=request.tone.value,
            special_message=request.message
        )
        logger.debug("[%s] Script generated: %d characters", job_id, len(script))

        # Step 2: Generate audio with ElevenLabs
        logger.debug("[%s] Generating audio with ElevenLabs...", job_id)
        elevenlabs = ElevenLabsService()
        audio_bytes = await elevenlabs.generate_audio(
            text=script,
            character=request.character
        )
        logger.debug("[%s] Audio generated: %d bytes", job_id, len(audio_bytes))

        # Step 3: Upload audio to S3 (or save locally if S3 fails)
        logger.debug("[%s] Uploading audio...", job_id)
        audio_url = await StorageService().upload_audio(audio_bytes, f"audio/{job_id}.mp3")

        # Fallback: Save audio locally and serve from backend
        if not audio_url:
            logger.warning("[%s] S3 upload failed, saving audio locally", job_id)
            local_audio_path = AUDIO_DIR / f"{job_id}.mp3"

            async with aiofiles.open(local_audio_path, 'wb') as f:
                await f.write(audio_bytes)

            # Use local backend URL (requires backend to be publicly accessible)
            # In production, use your actual domain. For development, use ngrok or similar
            audio_url = f"http://localhost:8000/api/audio/{job_id}"
            logger.info("[%s] Audio saved locally: %s", job_id, audio_url)

        logger.debug("[%s] Audio available at: %s", job_id, audio_url)

        # Step 4: Generate video with HeyGen (with callback_id for webhook correlation)
        logger.debug("[%s] Creating HeyGen video with callback_id...", job_id)
        heygen = HeyGenService()
        heygen_video_id = await heygen.create_video(
            audio_url=audio_url,
            character=request.character,
            callback_id=job_id  # Use job_id as callback_id for webhook correlation
        )

        # Update job with HeyGen video ID
        await supabase.update_job_status(
            job_id=job_id,
            status="processing",
            heygen_video_id=heygen_video_id
        )

        logger.info(
            "[%s] HeyGen job created: %s. Waiting for webhook notification...",
            job_id,
            heygen_video_id
        )

        # No polling! Webhook will handle completion/failure notifications

    except httpx.HTTPStatusError as e:
        # Parse user-friendly error message from API response
        error_message = str(e)
        error_payload: dict[str, Any] | None = None
        status_code = e.response.status_code if e.response else None

        # Log detailed error information for debugging
        logger.error(
            "[%s] HeyGen API Error - Status: %s, URL: %s, Request: %s, Response: %s",
            job_id,
            status_code,
            str(e.request.url),
            e.request.content.decode('utf-8') if e.request.content else "No body",
            e.response.text if e.response else "No response body"
        )

        if e.response is not None:
            try:
                error_payload = e.response.json()
            except Exception:  # pylint: disable=broad-exception-caught
                error_payload = None

        # Special handling for HeyGen 404 errors (often invalid avatar IDs)
        if "heygen.com" in str(e.request.url) and status_code == 404:
            error_message = (
                "HeyGen photo avatar not found. Please update HEYGEN_TALKING_PHOTO_ID_SANTA "
                "in .env with a valid talking_photo_id value. "
                "Visit http://localhost:8000/api/list-avatar-groups to find your photo avatars."
            )
        elif error_payload:
            detail = error_payload.get("detail")
            if detail:
                if isinstance(detail, dict):
                    error_status = detail.get("status", "error")
                    error_msg = detail.get("message", str(e))
                    error_message = f"{error_status}: {error_msg}"
                else:
                    error_message = str(detail)

        parent_message = get_user_friendly_failure_message(
            request.name,
            status_code,
            error_payload
        )

        logger.error("[%s] Video generation failed: %s", job_id, error_message)
        await supabase.update_job_status(
            job_id=job_id,
            status="failed",
            error_message=error_message
        )

        # Send failure email
        try:
            email_service = EmailService()
            await email_service.send_failure_email(
                email=request.email,
                job_id=job_id,
                child_name=request.name,
                error_message=error_message,
                user_message=parent_message
            )
        except Exception as email_error:  # pylint: disable=broad-exception-caught
            logger.error("[%s] Failed to send failure email: %s", job_id, email_error)

    except Exception as e:  # pylint: disable=broad-exception-caught
        error_message = f"{type(e).__name__}: {str(e)}"
        logger.error("[%s] Video generation failed: %s", job_id, error_message, exc_info=True)

        parent_message = get_user_friendly_failure_message(
            request.name,
            None,
            None
        )

        await supabase.update_job_status(
            job_id=job_id,
            status="failed",
            error_message=error_message
        )

        # Send failure email
        try:
            email_service = EmailService()
            await email_service.send_failure_email(
                email=request.email,
                job_id=job_id,
                child_name=request.name,
                error_message=error_message,
                user_message=parent_message
            )
        except Exception as email_error:  # pylint: disable=broad-exception-caught
            logger.error("[%s] Failed to send failure email: %s", job_id, email_error)


@router.post("/generate-video", response_model=VideoResponse)
async def generate_video(
    request: VideoRequest,
    background_tasks: BackgroundTasks
):
    """
    Initiate video generation process.

    This endpoint:
    1. Creates a job in Supabase
    2. Sends confirmation email
    3. Starts background video generation
    4. Returns immediately with job_id

    The actual video completion will be handled via HeyGen webhook.

    Args:
        request: Video generation request with child details
        background_tasks: FastAPI background tasks

    Returns:
        VideoResponse with job_id and initial status
    """
    job_id = str(uuid.uuid4())
    supabase = SupabaseService()

    try:
        # Create job in database
        await supabase.create_job(
            job_id=job_id,
            email=request.email,
            request_data=request.model_dump()
        )

        # Send confirmation email immediately
        try:
            email_service = EmailService()
            await email_service.send_confirmation_email(
                email=request.email,
                job_id=job_id,
                child_name=request.name
            )
            logger.info("[%s] Confirmation email sent to %s", job_id, request.email)
        except Exception as e:  # pylint: disable=broad-exception-caught
            # Don't fail the request if email fails
            logger.error("[%s] Failed to send confirmation email: %s", job_id, e)

        # Start background processing unless running under tests
        if settings.is_test:
            logger.info("[%s] Test mode detected; skipping background video generation.", job_id)
        else:
            background_tasks.add_task(process_video_generation, job_id, request)

        return VideoResponse(
            job_id=job_id,
            status=VideoStatus.PENDING,
            message="Video generation started successfully"
        )

    except Exception as e:  # pylint: disable=broad-exception-caught
        logger.error("Failed to create video job: %s", e, exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to start video generation. Please try again."
        ) from e


@router.get("/video-status/{job_id}", response_model=VideoStatusResponse)
async def get_video_status(job_id: str):
    """
    Check the status of a video generation job.

    This endpoint retrieves job status from Supabase database.
    Used by frontend to poll for updates (though email is the primary notification method).

    Args:
        job_id: The unique job identifier

    Returns:
        VideoStatusResponse with current status and video URL if ready

    Raises:
        HTTPException: If job_id is not found
    """
    try:
        supabase = SupabaseService()
        job = await supabase.get_job(job_id)

        if not job:
            raise HTTPException(status_code=404, detail="Job not found")

        return VideoStatusResponse(
            job_id=job_id,
            status=map_job_status(job.get("status")),
            video_url=job.get("video_url"),
            error=job.get("error_message"),
            progress=None  # Progress not tracked in webhook-based approach
        )

    except HTTPException:
        raise
    except Exception as e:  # pylint: disable=broad-exception-caught
        logger.error("Failed to get job status for %s: %s", job_id, e, exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to retrieve job status") from e


@router.get("/jobs/{job_id}", response_model=JobDetailResponse)
async def get_job_details(job_id: str):
    """
    Retrieve detailed information about a video job.

    Returns status, request data, timestamps, and links so the frontend
    can render a status page.
    """
    try:
        supabase = SupabaseService()
        job = await supabase.get_job(job_id)

        if not job:
            raise HTTPException(status_code=404, detail="Job not found")

        request_data = job.get("request_data") or {}

        return JobDetailResponse(
            job_id=job_id,
            status=map_job_status(job.get("status")),
            child_name=request_data.get("name"),
            video_url=job.get("video_url"),
            error=job.get("error_message"),
            created_at=job.get("created_at"),
            completed_at=job.get("completed_at"),
            request_data=request_data
        )

    except HTTPException:
        raise
    except Exception as e:  # pylint: disable=broad-exception-caught
        logger.error("Failed to get job details for %s: %s", job_id, e, exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to retrieve job details") from e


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


@router.get("/test-elevenlabs")
async def test_elevenlabs():
    """
    Test ElevenLabs API connection and credentials.

    Returns:
        Dictionary with test results
    """
    try:
        elevenlabs = ElevenLabsService()
        logger.info("Testing ElevenLabs API connection")

        # Try to get available voices
        voices_data = await elevenlabs.get_voices()

        return {
            "status": "success",
            "message": "ElevenLabs API is working",
            "voices_count": len(voices_data.get("voices", [])),
            "configured_voice_ids": {
                "santa": elevenlabs.voice_id_santa
            }
        }
    except Exception as e:  # pylint: disable=broad-exception-caught
        logger.error(f"ElevenLabs test failed: {type(e).__name__}: {str(e)}", exc_info=True)
        return {
            "status": "error",
            "message": str(e),
            "error_type": type(e).__name__
        }


@router.get("/list-voices")
async def list_voices():
    """
    List all available ElevenLabs voices.

    Returns:
        Dictionary with all available voices and their IDs
    """
    try:
        elevenlabs = ElevenLabsService()
        voices_data = await elevenlabs.get_voices()

        # Format the voices for easy reading
        voices_list = []
        for voice in voices_data.get("voices", []):
            voices_list.append({
                "voice_id": voice.get("voice_id"),
                "name": voice.get("name"),
                "category": voice.get("category"),
                "labels": voice.get("labels", {}),
            })

        return {
            "status": "success",
            "voices": voices_list,
            "total_count": len(voices_list)
        }
    except Exception as e:  # pylint: disable=broad-exception-caught
        logger.error(f"Failed to list voices: {type(e).__name__}: {str(e)}", exc_info=True)
        return {
            "status": "error",
            "message": str(e),
            "error_type": type(e).__name__
        }


@router.post("/test-tts")
async def test_tts(voice_id: str = "JBFqnCBsd6RMkjVDRZzb", text: str = "Hello world"):
    """
    Diagnostic endpoint to test text-to-speech directly.

    Args:
        voice_id: The voice ID to test (defaults to George)
        text: Text to convert to speech (keep short)

    Returns:
        Dictionary with test results or error details
    """
    try:
        elevenlabs = ElevenLabsService()

        logger.info(f"Testing TTS with voice_id: {voice_id}, text: {text}")

        audio_bytes = await elevenlabs.generate_audio(
            text=text,
            character=Character.SANTA
        )

        return {
            "status": "success",
            "audio_size_bytes": len(audio_bytes),
            "text_length": len(text),
            "voice_id_tested": voice_id,
            "message": "TTS successful!"
        }
    except httpx.HTTPStatusError as e:
        error_response = {
            "status": "error",
            "error_type": "HTTPStatusError",
            "status_code": e.response.status_code,
            "response_body": e.response.text,
            "url": str(e.request.url),
            "method": e.request.method
        }
        logger.error(f"TTS test failed: {error_response}")
        return error_response
    except Exception as e:  # pylint: disable=broad-exception-caught
        error_response = {
            "status": "error",
            "error_type": type(e).__name__,
            "message": str(e)
        }
        logger.error(f"TTS test failed: {error_response}", exc_info=True)
        return error_response


@router.get("/list-heygen-avatars")
async def list_heygen_avatars():
    """
    List all available HeyGen avatars.

    This endpoint helps you find valid avatar IDs to use in your configuration.

    Returns:
        Dictionary with avatar list and configured avatar IDs
    """
    try:
        heygen = HeyGenService()
        logger.info("Listing HeyGen avatars")

        # Get all available avatars
        avatars_data = await heygen.list_avatars()

        # Extract and format avatar information
        avatars_list = []
        if "data" in avatars_data and "avatars" in avatars_data["data"]:
            for avatar in avatars_data["data"]["avatars"]:
                avatars_list.append({
                    "avatar_id": avatar.get("avatar_id"),
                    "avatar_name": avatar.get("avatar_name"),
                    "gender": avatar.get("gender"),
                    "preview_image": avatar.get("preview_image_url"),
                })

        return {
            "status": "success",
            "message": "HeyGen API is working",
            "total_avatars": len(avatars_list),
            "avatars": avatars_list[:20],  # Limit to first 20 for readability
            "configured_avatar_ids": {
                "santa": heygen.avatar_id_santa
            },
            "note": "Update HEYGEN_AVATAR_ID_SANTA in .env with a valid avatar_id value"
        }
    except httpx.HTTPStatusError as e:
        error_response = {
            "status": "error",
            "error_type": "HTTPStatusError",
            "status_code": e.response.status_code,
            "response_body": e.response.text,
            "message": "Failed to fetch HeyGen avatars. Check your HEYGEN_API_KEY in .env"
        }
        logger.error("HeyGen avatar list failed: %s", error_response)
        return error_response
    except Exception as e:  # pylint: disable=broad-exception-caught
        error_response = {
            "status": "error",
            "error_type": type(e).__name__,
            "message": str(e)
        }
        logger.error("HeyGen avatar list failed: %s", error_response, exc_info=True)
        return error_response


@router.get("/list-avatar-groups")
async def list_avatar_groups():
    """
    List all photo avatar groups.

    Photo avatars (created by uploading photos) are organized in groups.
    This endpoint helps you find your avatar groups and their IDs.

    Returns:
        Dictionary with avatar groups list
    """
    try:
        heygen = HeyGenService()
        logger.info("Listing avatar groups")

        # Get all avatar groups
        groups_data = await heygen.list_avatar_groups()

        # Extract and format group information
        groups_list = []
        if "data" in groups_data and "avatar_group_list" in groups_data["data"]:
            for group in groups_data["data"]["avatar_group_list"]:
                groups_list.append({
                    "group_id": group.get("id"),
                    "name": group.get("name"),
                    "num_looks": group.get("num_looks"),
                    "train_status": group.get("train_status"),
                    "preview_image": group.get("preview_image_url"),
                })

        return {
            "status": "success",
            "total_groups": len(groups_list),
            "groups": groups_list,
            "note": "Use /api/list-avatars-in-group/{group_id} to see avatars in each group"
        }
    except httpx.HTTPStatusError as e:
        error_response = {
            "status": "error",
            "error_type": "HTTPStatusError",
            "status_code": e.response.status_code,
            "response_body": e.response.text,
            "message": "Failed to fetch avatar groups. Check your HEYGEN_API_KEY in .env"
        }
        logger.error("Avatar groups list failed: %s", error_response)
        return error_response
    except Exception as e:  # pylint: disable=broad-exception-caught
        error_response = {
            "status": "error",
            "error_type": type(e).__name__,
            "message": str(e)
        }
        logger.error("Avatar groups list failed: %s", error_response, exc_info=True)
        return error_response


@router.get("/list-avatars-in-group/{group_id}")
async def list_avatars_in_group(group_id: str):
    """
    List all avatars (looks) in a specific avatar group.

    Each avatar look has a unique ID that you can use as HEYGEN_TALKING_PHOTO_ID_SANTA
    in your .env file.

    Args:
        group_id: The avatar group ID

    Returns:
        Dictionary with avatars list and their talking_photo_id values
    """
    try:
        heygen = HeyGenService()
        logger.info("Listing avatars in group: %s", group_id)

        # Get all avatars in the group
        avatars_data = await heygen.list_avatars_in_group(group_id)

        # Extract and format avatar information
        avatars_list = []
        if "data" in avatars_data and "avatar_list" in avatars_data["data"]:
            for avatar in avatars_data["data"]["avatar_list"]:
                avatars_list.append({
                    "talking_photo_id": avatar.get("id"),
                    "look_name": avatar.get("look_name"),
                    "preview_image": avatar.get("preview_image_url"),
                    "created_at": avatar.get("created_at"),
                })

        return {
            "status": "success",
            "group_id": group_id,
            "total_avatars": len(avatars_list),
            "avatars": avatars_list,
            "configured_talking_photo_ids": {
                "santa": heygen.avatar_id_santa
            },
            "note": "Copy the talking_photo_id value and use it as HEYGEN_TALKING_PHOTO_ID_SANTA in .env"
        }
    except httpx.HTTPStatusError as e:
        error_response = {
            "status": "error",
            "error_type": "HTTPStatusError",
            "status_code": e.response.status_code,
            "response_body": e.response.text,
            "message": f"Failed to fetch avatars in group {group_id}. Check if group_id is valid."
        }
        logger.error("Avatars in group list failed: %s", error_response)
        return error_response
    except Exception as e:  # pylint: disable=broad-exception-caught
        error_response = {
            "status": "error",
            "error_type": type(e).__name__,
            "message": str(e)
        }
        logger.error("Avatars in group list failed: %s", error_response, exc_info=True)
        return error_response


@router.get("/audio/{job_id}")
async def serve_audio(job_id: str):
    """
    Serve audio file for a specific job.

    This endpoint serves locally stored audio files when S3 upload fails.

    Args:
        job_id: The job ID for which to serve audio

    Returns:
        FileResponse with the audio file

    Raises:
        HTTPException: If audio file is not found
    """
    audio_path = AUDIO_DIR / f"{job_id}.mp3"

    if not audio_path.exists():
        raise HTTPException(status_code=404, detail=f"Audio file not found for job {job_id}")

    return FileResponse(
        path=audio_path,
        media_type="audio/mpeg",
        filename=f"{job_id}.mp3"
    )


def verify_webhook_signature(payload: bytes, signature: str, secret: str) -> bool:
    """
    Verify HeyGen webhook signature using HMAC.

    Args:
        payload: Raw request body bytes
        signature: Signature from X-HeyGen-Signature header
        secret: Webhook secret from settings

    Returns:
        True if signature is valid, False otherwise
    """
    if not secret:
        logger.warning("Webhook secret not configured - skipping verification")
        return True  # Allow webhooks in development if secret not set

    if not signature:
        if settings.is_development:
            logger.warning("Webhook signature header missing - ignoring in development")
            return True
        logger.warning("Webhook signature header missing")
        return False

    try:
        secret_bytes = secret.encode()
        signature_bytes = hmac.new(
            secret_bytes,
            payload,
            digestmod='sha256'
        ).digest()

        expected_signatures = {
            signature_bytes.hex(),
            base64.b64encode(signature_bytes).decode()
        }
        expected_signatures.update({f"sha256={sig}" for sig in expected_signatures})

        for expected in expected_signatures:
            if hmac.compare_digest(signature, expected):
                return True

        logger.warning(
            "Webhook signature mismatch. Received: %s Expected hex: %s",
            signature,
            signature_bytes.hex()
        )
        return False

    except Exception as e:  # pylint: disable=broad-exception-caught
        logger.error("Webhook signature verification failed: %s", e)
        return False


def get_user_friendly_failure_message(
    child_name: str,
    status_code: int | None,
    error_payload: dict[str, Any] | None
) -> str:
    """Return a parent-friendly explanation for failure emails."""
    child_ref = child_name or "your child's"
    default = (
        f"Our workshop hit a technical hiccup while creating {child_ref} video. "
        "Please give us a little time and try again, or reply to this email so we can help."
    )

    if status_code == 429:
        error_code = (
            (error_payload or {})
            .get("error", {})
            .get("code")
        )
        if error_code == "trial_video_limit_exceeded":
            return (
                "We reached today's limit on our HeyGen credits. "
                "Because this is a small, non-commercial beta, we occasionally have to wait "
                "for our trial plan to refresh before making more videos. "
                "We'll keep your request safe—please try again tomorrow or reply to this email "
                "if you'd like us to prioritize it."
            )
        return (
            "We're getting more requests than our video elves can handle right now. "
            "Please try again soon or reply to this email so we can nudge things along."
        )

    if status_code and status_code >= 500:
        return (
            "HeyGen is having a temporary outage, so we couldn't finish this video. "
            "We'll keep monitoring their status and let you know when it's ready."
        )

    return default


async def handle_video_success(job_id: str, video_url: str, heygen_video_id: str):
    """
    Handle successful video generation.

    Args:
        job_id: Job identifier (callback_id from webhook)
        video_url: URL to the completed video
        heygen_video_id: HeyGen's video ID
    """
    try:
        logger.info("Video generation successful for job %s", job_id)

        supabase = SupabaseService()
        job = await supabase.get_job(job_id)

        if not job:
            logger.error("Job %s not found in database", job_id)
            return

        # Update job status in database
        await supabase.update_job_status(
            job_id=job_id,
            status="completed",
            video_url=video_url,
            heygen_video_id=heygen_video_id
        )

        # Send completion email
        email_service = EmailService()
        request_data = job.get("request_data", {})
        child_name = request_data.get("name", "")

        await email_service.send_completion_email(
            email=job["email"],
            job_id=job_id,
            child_name=child_name,
            video_url=f"https://yourdomain.com/video/{job_id}"  # Update with actual domain
        )

        logger.info("Completion email sent for job %s", job_id)

    except Exception as e:  # pylint: disable=broad-exception-caught
        logger.error("Failed to handle video success for job %s: %s", job_id, e, exc_info=True)


async def handle_video_failure(job_id: str, error_message: str):
    """
    Handle failed video generation.

    Args:
        job_id: Job identifier (callback_id from webhook)
        error_message: Error description
    """
    try:
        logger.error("Video generation failed for job %s: %s", job_id, error_message)

        supabase = SupabaseService()
        job = await supabase.get_job(job_id)

        if not job:
            logger.error("Job %s not found in database", job_id)
            return

        # Update job status in database
        await supabase.update_job_status(
            job_id=job_id,
            status="failed",
            error_message=error_message
        )

        # Send failure email
        email_service = EmailService()
        request_data = job.get("request_data", {})
        child_name = request_data.get("name", "")

        parent_message = get_user_friendly_failure_message(
            child_name,
            None,
            None
        )

        await email_service.send_failure_email(
            email=job["email"],
            job_id=job_id,
            child_name=child_name,
            error_message=error_message,
            user_message=parent_message
        )

        logger.info("Failure email sent for job %s", job_id)

    except Exception as e:  # pylint: disable=broad-exception-caught
        logger.error("Failed to handle video failure for job %s: %s", job_id, e, exc_info=True)


@router.options("/webhook/heygen")
async def heygen_webhook_options():
    """
    Handle OPTIONS request for HeyGen webhook validation.

    HeyGen sends an OPTIONS request to validate the endpoint before registration.
    """
    return {"status": "ok"}


@router.post("/webhook/heygen")
async def heygen_webhook(request: Request):
    """
    Handle HeyGen webhook notifications.

    Receives notifications when videos are completed or failed.
    Uses HMAC signature verification for security.

    Returns:
        Dictionary with acknowledgment
    """
    try:
        # Get raw body for signature verification
        body = await request.body()
        signature = request.headers.get("X-HeyGen-Signature", "")

        # Verify webhook signature
        if not verify_webhook_signature(body, signature, settings.heygen_webhook_secret):
            logger.warning("Invalid webhook signature")
            raise HTTPException(status_code=401, detail="Invalid signature")

        # Parse webhook data
        data = await request.json()
        payload = data.get("payload") or data
        event_type = payload.get("event_type")
        event_data = (
            payload.get("data")
            or payload.get("event_data")
            or {}
        )

        # Extract common fields
        callback_id = event_data.get("callback_id")  # This is our job_id
        video_id = event_data.get("video_id")

        logger.info(
            "Received HeyGen webhook event=%s callback_id=%s",
            event_type,
            callback_id or "unknown"
        )

        if not callback_id:
            logger.warning("Webhook missing callback_id")
            return {"status": "ignored", "reason": "missing callback_id"}

        # Handle different event types
        if event_type == "avatar_video.success":
            video_url = (
                event_data.get("video_url")
                or event_data.get("url")
                or event_data.get("video_share_page_url")
            )
            if not video_url:
                logger.error("Success webhook missing video_url")
                return {"status": "error", "reason": "missing video_url"}

            await handle_video_success(callback_id, video_url, video_id)
            return {"status": "ok", "message": "Video success processed"}

        if event_type == "avatar_video.fail":
            error = event_data.get("error", "Unknown error")
            await handle_video_failure(callback_id, error)
            return {"status": "ok", "message": "Video failure processed"}

        logger.warning("Unknown event type: %s", event_type)
        return {"status": "ignored", "reason": f"unknown event type: {event_type}"}

    except HTTPException:
        raise
    except Exception as e:  # pylint: disable=broad-exception-caught
        logger.error("Webhook processing failed: %s", e, exc_info=True)
        # Return 200 to prevent HeyGen from retrying
        return {"status": "error", "message": str(e)}


@router.get("/video/{job_id}")
async def get_video_by_id(job_id: str):
    """
    Get video job details by job ID.

    This endpoint is used by the frontend to display video information
    when users visit the dedicated video viewing page.

    Args:
        job_id: Job identifier

    Returns:
        Dictionary with job details including video URL if completed

    Raises:
        HTTPException: If job is not found
    """
    try:
        supabase = SupabaseService()
        job = await supabase.get_job(job_id)

        if not job:
            raise HTTPException(status_code=404, detail="Video not found")

        # Return relevant fields
        return {
            "job_id": job["id"],
            "status": job["status"],
            "video_url": job.get("video_url"),
            "error_message": job.get("error_message"),
            "created_at": job.get("created_at"),
            "completed_at": job.get("completed_at"),
            "request_data": job.get("request_data", {})
        }

    except HTTPException:
        raise
    except Exception as e:  # pylint: disable=broad-exception-caught
        logger.error("Failed to retrieve video %s: %s", job_id, e, exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to retrieve video") from e
