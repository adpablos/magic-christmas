"""HeyGen API service for avatar video generation."""

import asyncio
import logging
from typing import Any

import httpx

from app.core.config import settings
from app.models.video import Character

logger = logging.getLogger(__name__)


class HeyGenService:
    """Service for interacting with HeyGen API."""

    BASE_URL = "https://api.heygen.com/v2"

    def __init__(self):
        """Initialize the HeyGen service."""
        self.api_key = settings.heygen_api_key
        self.avatar_id_santa = settings.heygen_talking_photo_id_santa

    async def create_video(
        self,
        audio_url: str,
        character: Character,
        callback_id: str | None = None
    ) -> str:
        """
        Create a video using HeyGen API.

        Args:
            audio_url: URL to the audio file
            character: Character type (santa)
            callback_id: Optional callback ID for webhook correlation (usually job_id)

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
                    "type": "talking_photo",
                    "talking_photo_id": avatar_id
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
                "width": 1280,
                "height": 720
            },
            "aspect_ratio": "16:9",
            "test": settings.environment == "development"
        }

        # Add callback_id if provided (for webhook correlation)
        if callback_id:
            data["callback_id"] = callback_id

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(url, json=data, headers=headers)
            response.raise_for_status()
            result = response.json()

            # Log the full response for debugging
            logger.info("HeyGen video generation response: %s", result)

            video_id = result.get("data", {}).get("video_id", "")
            logger.info("Extracted video_id: %s (callback_id: %s)", video_id, callback_id)

            return video_id

    async def get_video_status(self, video_id: str) -> dict[str, Any]:
        """
        Check the status of a video generation job.

        Args:
            video_id: The HeyGen video job ID

        Returns:
            Dictionary with status information including video_url when complete

        Raises:
            httpx.HTTPError: If the API request fails
        """
        # Note: Video status uses v1 endpoint with query parameter format
        url = f"https://api.heygen.com/v1/video_status.get?video_id={video_id}"

        headers = {
            "X-Api-Key": self.api_key,
            "Accept": "application/json"
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            return response.json()

    async def wait_for_video(
        self,
        video_id: str,
        max_wait_seconds: int = 300,
        poll_interval: int = 5
    ) -> str | None:
        """
        Poll HeyGen until a video completes or fails.

        Args:
            video_id: HeyGen job identifier.
            max_wait_seconds: Maximum total wait time.
            poll_interval: Delay between polls.

        Returns:
            Video URL if completed, otherwise None.
        """
        elapsed = 0
        while elapsed <= max_wait_seconds:
            status = await self.get_video_status(video_id)
            data = status.get("data") or {}
            state = (data.get("status") or "").lower()

            if state in {"completed", "success"} and data.get("video_url"):
                return data["video_url"]

            if state == "failed":
                return None

            await asyncio.sleep(poll_interval)
            elapsed += poll_interval

        return None

    def _get_avatar_id(self, character: Character) -> str:
        """Get the appropriate avatar ID for the character."""
        if character == Character.SANTA and self.avatar_id_santa:
            return self.avatar_id_santa
        return self.avatar_id_santa or "default_santa_avatar"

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

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            return response.json()

    async def list_avatar_groups(self) -> dict:
        """
        Get list of photo avatar groups.

        Photo avatars (created by uploading photos) are organized in groups.
        Each group can have multiple avatar looks.

        Returns:
            Dictionary containing avatar groups with their IDs
        """
        url = f"{self.BASE_URL}/avatar_group.list"

        headers = {
            "X-Api-Key": self.api_key,
            "Content-Type": "application/json"
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            return response.json()

    async def list_avatars_in_group(self, group_id: str) -> dict:
        """
        Get list of avatars (looks) in a specific avatar group.

        Each avatar look has a unique ID that can be used as talking_photo_id
        when creating videos with photo avatars.

        Args:
            group_id: The avatar group identifier

        Returns:
            Dictionary containing avatar looks with their talking_photo_id values
        """
        url = f"{self.BASE_URL}/avatar_group/{group_id}/avatars"

        headers = {
            "X-Api-Key": self.api_key
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            return response.json()
