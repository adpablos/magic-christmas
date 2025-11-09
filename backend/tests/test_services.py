"""Tests for external service integrations."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.services.elevenlabs import ElevenLabsService
from app.services.heygen import HeyGenService
from app.models.video import Character


class TestElevenLabsService:
    """Tests for ElevenLabs service."""

    @pytest.mark.asyncio
    async def test_generate_audio_santa(self, mock_elevenlabs_response):
        """Test audio generation for Santa character."""
        service = ElevenLabsService()

        with patch('httpx.AsyncClient') as mock_client:
            mock_response = MagicMock()
            mock_response.content = mock_elevenlabs_response
            mock_response.raise_for_status = MagicMock()

            mock_context = MagicMock()
            mock_context.__aenter__ = AsyncMock(return_value=mock_context)
            mock_context.__aexit__ = AsyncMock(return_value=None)
            mock_context.post = AsyncMock(return_value=mock_response)
            mock_client.return_value = mock_context

            audio = await service.generate_audio(
                text="Ho ho ho!",
                character=Character.SANTA
            )

            assert audio == mock_elevenlabs_response

    @pytest.mark.asyncio
    async def test_generate_audio_wisemen(self, mock_elevenlabs_response):
        """Test audio generation for Wise Men character."""
        service = ElevenLabsService()

        with patch('httpx.AsyncClient') as mock_client:
            mock_response = MagicMock()
            mock_response.content = mock_elevenlabs_response
            mock_response.raise_for_status = MagicMock()

            mock_context = MagicMock()
            mock_context.__aenter__ = AsyncMock(return_value=mock_context)
            mock_context.__aexit__ = AsyncMock(return_value=None)
            mock_context.post = AsyncMock(return_value=mock_response)
            mock_client.return_value = mock_context

            audio = await service.generate_audio(
                text="Felices Reyes!",
                character=Character.WISEMEN
            )

            assert audio == mock_elevenlabs_response

    def test_get_voice_id_santa(self):
        """Test getting voice ID for Santa."""
        service = ElevenLabsService()
        voice_id = service._get_voice_id(Character.SANTA)
        assert voice_id is not None

    def test_get_voice_id_wisemen(self):
        """Test getting voice ID for Wise Men."""
        service = ElevenLabsService()
        voice_id = service._get_voice_id(Character.WISEMEN)
        assert voice_id is not None


class TestHeyGenService:
    """Tests for HeyGen service."""

    @pytest.mark.asyncio
    async def test_create_video(self, mock_heygen_response):
        """Test video creation."""
        service = HeyGenService()

        with patch('httpx.AsyncClient') as mock_client:
            mock_response = MagicMock()
            mock_response.json = MagicMock(return_value=mock_heygen_response)
            mock_response.raise_for_status = MagicMock()

            mock_context = MagicMock()
            mock_context.__aenter__ = AsyncMock(return_value=mock_context)
            mock_context.__aexit__ = AsyncMock(return_value=None)
            mock_context.post = AsyncMock(return_value=mock_response)
            mock_client.return_value = mock_context

            video_id = await service.create_video(
                audio_url="https://example.com/audio.mp3",
                character=Character.SANTA
            )

            assert video_id == "test-video-id-12345"

    @pytest.mark.asyncio
    async def test_get_video_status(self, mock_heygen_status_completed):
        """Test getting video status."""
        service = HeyGenService()

        with patch('httpx.AsyncClient') as mock_client:
            mock_response = MagicMock()
            mock_response.json = MagicMock(return_value=mock_heygen_status_completed)
            mock_response.raise_for_status = MagicMock()

            mock_context = MagicMock()
            mock_context.__aenter__ = AsyncMock(return_value=mock_context)
            mock_context.__aexit__ = AsyncMock(return_value=None)
            mock_context.get = AsyncMock(return_value=mock_response)
            mock_client.return_value = mock_context

            status = await service.get_video_status("test-video-id-12345")

            assert status["data"]["status"] == "completed"
            assert "video_url" in status["data"]

    @pytest.mark.asyncio
    async def test_wait_for_video_completed(self, mock_heygen_status_completed):
        """Test waiting for video completion."""
        service = HeyGenService()

        with patch('httpx.AsyncClient') as mock_client:
            mock_response = MagicMock()
            mock_response.json = MagicMock(return_value=mock_heygen_status_completed)
            mock_response.raise_for_status = MagicMock()

            mock_context = MagicMock()
            mock_context.__aenter__ = AsyncMock(return_value=mock_context)
            mock_context.__aexit__ = AsyncMock(return_value=None)
            mock_context.get = AsyncMock(return_value=mock_response)
            mock_client.return_value = mock_context

            video_url = await service.wait_for_video(
                "test-video-id-12345",
                max_wait_seconds=10,
                poll_interval=1
            )

            assert video_url == "https://example.com/video.mp4"

    @pytest.mark.asyncio
    async def test_wait_for_video_failed(self):
        """Test waiting for video that fails."""
        service = HeyGenService()

        mock_failed_response = {
            "data": {
                "video_id": "test-video-id-12345",
                "status": "failed"
            }
        }

        with patch('httpx.AsyncClient') as mock_client:
            mock_response = MagicMock()
            mock_response.json = MagicMock(return_value=mock_failed_response)
            mock_response.raise_for_status = MagicMock()

            mock_context = MagicMock()
            mock_context.__aenter__ = AsyncMock(return_value=mock_context)
            mock_context.__aexit__ = AsyncMock(return_value=None)
            mock_context.get = AsyncMock(return_value=mock_response)
            mock_client.return_value = mock_context

            video_url = await service.wait_for_video(
                "test-video-id-12345",
                max_wait_seconds=10,
                poll_interval=1
            )

            assert video_url is None

    def test_get_avatar_id_santa(self):
        """Test getting avatar ID for Santa."""
        service = HeyGenService()
        avatar_id = service._get_avatar_id(Character.SANTA)
        assert avatar_id is not None

    def test_get_avatar_id_wisemen(self):
        """Test getting avatar ID for Wise Men."""
        service = HeyGenService()
        avatar_id = service._get_avatar_id(Character.WISEMEN)
        assert avatar_id is not None
