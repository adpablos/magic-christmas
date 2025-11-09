"""ElevenLabs API service for text-to-speech."""

import httpx
from typing import Optional
from app.core.config import settings
from app.models.video import Character


class ElevenLabsService:
    """Service for interacting with ElevenLabs API."""

    BASE_URL = "https://api.elevenlabs.io/v1"

    def __init__(self):
        """Initialize the ElevenLabs service."""
        self.api_key = settings.elevenlabs_api_key
        self.voice_id_santa = settings.elevenlabs_voice_id_santa
        self.voice_id_wiseman = settings.elevenlabs_voice_id_wiseman

    async def generate_audio(
        self,
        text: str,
        character: Character,
        output_path: Optional[str] = None
    ) -> bytes:
        """
        Generate audio from text using ElevenLabs API.

        Args:
            text: The script text to convert to speech
            character: Character type (santa or wisemen)
            output_path: Optional path to save the audio file

        Returns:
            Audio file content as bytes

        Raises:
            httpx.HTTPError: If the API request fails
        """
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
            response.raise_for_status()

            audio_content = response.content

            if output_path:
                with open(output_path, 'wb') as f:
                    f.write(audio_content)

            return audio_content

    def _get_voice_id(self, character: Character) -> str:
        """Get the appropriate voice ID for the character."""
        if character == Character.SANTA:
            return self.voice_id_santa or "default_santa_voice"
        else:
            return self.voice_id_wiseman or "default_wiseman_voice"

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
