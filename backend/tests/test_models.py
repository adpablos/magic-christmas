"""Tests for data models."""

import pytest
from pydantic import ValidationError

from app.models.video import (
    Character,
    Tone,
    VideoRequest,
    VideoResponse,
    VideoStatus,
    VideoStatusResponse,
)


class TestVideoRequest:
    """Tests for VideoRequest model."""

    def test_valid_request(self, sample_video_request):
        """Test creating a valid video request."""
        request = VideoRequest(**sample_video_request)
        assert request.character == Character.SANTA
        assert request.name == "María"
        assert request.age == 7
        assert request.tone == Tone.WARM

    def test_invalid_age_too_low(self, sample_video_request):
        """Test age validation (too low)."""
        sample_video_request["age"] = 0
        with pytest.raises(ValidationError):
            VideoRequest(**sample_video_request)

    def test_invalid_age_too_high(self, sample_video_request):
        """Test age validation (too high)."""
        sample_video_request["age"] = 19
        with pytest.raises(ValidationError):
            VideoRequest(**sample_video_request)

    def test_invalid_character(self, sample_video_request):
        """Test invalid character value."""
        sample_video_request["character"] = "invalid"
        with pytest.raises(ValidationError):
            VideoRequest(**sample_video_request)

    def test_name_too_long(self, sample_video_request):
        """Test name length validation."""
        sample_video_request["name"] = "A" * 51
        with pytest.raises(ValidationError):
            VideoRequest(**sample_video_request)

    def test_optional_message(self, sample_video_request):
        """Test optional message field."""
        del sample_video_request["message"]
        request = VideoRequest(**sample_video_request)
        assert request.message is None

    def test_default_tone(self, sample_video_request):
        """Test default tone value."""
        del sample_video_request["tone"]
        request = VideoRequest(**sample_video_request)
        assert request.tone == Tone.WARM

    def test_name_trimming(self, sample_video_request):
        """Test that name is trimmed."""
        sample_video_request["name"] = "  María  "
        request = VideoRequest(**sample_video_request)
        assert request.name == "María"


class TestVideoResponse:
    """Tests for VideoResponse model."""

    def test_valid_response(self):
        """Test creating a valid video response."""
        response = VideoResponse(
            job_id="test-123",
            status=VideoStatus.PENDING,
            message="Started"
        )
        assert response.job_id == "test-123"
        assert response.status == VideoStatus.PENDING


class TestVideoStatusResponse:
    """Tests for VideoStatusResponse model."""

    def test_pending_status(self):
        """Test pending status response."""
        response = VideoStatusResponse(
            job_id="test-123",
            status=VideoStatus.PENDING,
            progress=0
        )
        assert response.job_id == "test-123"
        assert response.status == VideoStatus.PENDING
        assert response.video_url is None

    def test_done_status(self):
        """Test done status response with video URL."""
        response = VideoStatusResponse(
            job_id="test-123",
            status=VideoStatus.DONE,
            video_url="https://example.com/video.mp4",
            progress=100
        )
        assert response.status == VideoStatus.DONE
        assert response.video_url == "https://example.com/video.mp4"

    def test_error_status(self):
        """Test error status response."""
        response = VideoStatusResponse(
            job_id="test-123",
            status=VideoStatus.ERROR,
            error="Something went wrong"
        )
        assert response.status == VideoStatus.ERROR
        assert response.error == "Something went wrong"
