"""HeyGen API service for avatar video generation."""

import httpx
import asyncio
from typing import Optional, Dict, Any
from app.core.config import settings
from app.models.video import Character, VideoStatus


class HeyGenService:
    """Service for interacting with HeyGen API."""

    BASE_URL = "https://api.heygen.com/v2"

    def __init__(self):
        """Initialize the HeyGen service."""
        self.api_key = settings.heygen_api_key
        self.avatar_id_santa = settings.heygen_avatar_id_santa
        self.avatar_id_wiseman = settings.heygen_avatar_id_wiseman

    async def create_video(
        self,
        audio_url: str,
        character: Character,
        script_text: str
    ) -> str:
        """
        Create a video using HeyGen API.

        Args:
            audio_url: URL to the audio file
            character: Character type (santa or wisemen)
            script_text: The script text for subtitles

        Returns:
            Video job ID from HeyGen

        Raises:
            httpx.HTTPError: If the API request fails
        """
        avatar_id = self._get_avatar_id(character)

        url = f"{self.BASE_URL}/video/generate"

        headers = {
            "X-Api-Key": self.api_key,
            "Content-Type": "application/json"
        }

        data = {
            "video_inputs": [{
                "character": {
                    "type": "avatar",
                    "avatar_id": avatar_id,
                    "avatar_style": "normal"
                },
                "voice": {
                    "type": "audio",
                    "audio_url": audio_url
                },
                "background": {
                    "type": "color",
                    "value": "#1a472a" if character == Character.SANTA else "#1a1a4a"
                }
            }],
            "dimension": {
                "width": 1920,
                "height": 1080
            },
            "aspect_ratio": "16:9",
            "test": settings.environment == "development"
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(url, json=data, headers=headers)
            response.raise_for_status()
            result = response.json()
            return result.get("data", {}).get("video_id", "")

    async def get_video_status(self, video_id: str) -> Dict[str, Any]:
        """
        Check the status of a video generation job.

        Args:
            video_id: The HeyGen video job ID

        Returns:
            Dictionary with status information including video_url when complete

        Raises:
            httpx.HTTPError: If the API request fails
        """
        url = f"{self.BASE_URL}/video/{video_id}"

        headers = {
            "X-Api-Key": self.api_key
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            return response.json()

    async def wait_for_video(
        self,
        video_id: str,
        max_wait_seconds: int = 120,
        poll_interval: int = 5
    ) -> Optional[str]:
        """
        Wait for video to be ready and return the URL.

        Args:
            video_id: The HeyGen video job ID
            max_wait_seconds: Maximum time to wait in seconds
            poll_interval: How often to check status in seconds

        Returns:
            Video URL when ready, None if timeout or error
        """
        elapsed = 0

        while elapsed < max_wait_seconds:
            status_data = await self.get_video_status(video_id)
            status = status_data.get("data", {}).get("status", "")

            if status == "completed":
                return status_data.get("data", {}).get("video_url", "")
            elif status == "failed":
                return None

            await asyncio.sleep(poll_interval)
            elapsed += poll_interval

        return None

    def _get_avatar_id(self, character: Character) -> str:
        """Get the appropriate avatar ID for the character."""
        if character == Character.SANTA:
            return self.avatar_id_santa or "default_santa_avatar"
        else:
            return self.avatar_id_wiseman or "default_wiseman_avatar"

    async def list_avatars(self) -> dict:
        """
        Get list of available avatars from HeyGen.

        Returns:
            Dictionary containing available avatars
        """
        url = f"{self.BASE_URL}/avatars"

        headers = {
            "X-Api-Key": self.api_key
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            return response.json()
