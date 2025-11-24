"""ElevenLabs API service for text-to-speech."""


import logging

import httpx

from app.core.config import settings
from app.models.video import Character

logger = logging.getLogger(__name__)


class ElevenLabsService:
    """Service for interacting with ElevenLabs API."""

    BASE_URL = "https://api.elevenlabs.io/v1"

    def __init__(self):
        """Initialize the ElevenLabs service."""
        self.api_key = settings.elevenlabs_api_key
        self.voice_id_santa = settings.elevenlabs_voice_id_santa

    async def generate_audio(
        self,
        text: str,
        character: Character,
        output_path: str | None = None
    ) -> bytes:
        """
        Generate audio from text using ElevenLabs API.

        Args:
            text: The script text to convert to speech
            character: Character type (santa)
            output_path: Optional path to save the audio file

        Returns:
            Audio file content as bytes

        Raises:
            httpx.HTTPError: If the API request fails
        """
        # pylint: disable=too-many-locals
        voice_id = self._get_voice_id(character)

        url = f"{self.BASE_URL}/text-to-speech/{voice_id}"

        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": self.api_key
        }

        data = {
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.75,
                "style": 0.5,
                "use_speaker_boost": True
            }
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(url, json=data, headers=headers)

            # Log error information if request fails (without sensitive data)
            if response.status_code != 200:
                error_body = response.text
                # Parse error details from response
                error_detail = "Unknown error"
                try:
                    error_json = response.json()
                    if "detail" in error_json:
                        detail = error_json["detail"]
                        if isinstance(detail, dict):
                            error_detail = detail.get("message", str(detail))
                        else:
                            error_detail = str(detail)
                except Exception:  # pylint: disable=broad-exception-caught
                    error_detail = error_body[:200]  # Truncate for safety

                logger.error(
                    "ElevenLabs API error - status_code=%s voice_id=%s error=%s",
                    response.status_code,
                    voice_id,
                    error_detail
                )

            response.raise_for_status()

            audio_content = response.content

            if output_path:
                with open(output_path, 'wb') as f:
                    f.write(audio_content)

            return audio_content

    def _get_voice_id(self, character: Character) -> str:
        """Get the appropriate voice ID for the character."""
        if character == Character.SANTA and self.voice_id_santa:
            return self.voice_id_santa
        return self.voice_id_santa or "default_santa_voice"

    async def get_voices(self) -> dict:
        """
        Get list of available voices from ElevenLabs.

        Returns:
            Dictionary containing available voices
        """
        url = f"{self.BASE_URL}/voices"

        headers = {
            "Accept": "application/json",
            "xi-api-key": self.api_key
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            return response.json()
