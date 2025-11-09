"""Test configuration and fixtures."""

import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)


@pytest.fixture
def sample_video_request():
    """Sample video request data for testing."""
    return {
        "character": "santa",
        "name": "María",
        "age": 7,
        "achievement": "learned to ride a bike",
        "wish": "wants a dollhouse",
        "tone": "warm",
        "message": "She has been very helpful this year"
    }


@pytest.fixture
def sample_video_request_wisemen():
    """Sample video request for Three Wise Men."""
    return {
        "character": "wisemen",
        "name": "Carlos",
        "age": 5,
        "achievement": "learned to read",
        "wish": "wants building blocks",
        "tone": "cheerful"
    }


@pytest.fixture
def mock_elevenlabs_response():
    """Mock response from ElevenLabs API."""
    return b"fake_audio_content_here"


@pytest.fixture
def mock_heygen_response():
    """Mock response from HeyGen API."""
    return {
        "data": {
            "video_id": "test-video-id-12345",
            "status": "pending"
        }
    }


@pytest.fixture
def mock_heygen_status_completed():
    """Mock completed status from HeyGen."""
    return {
        "data": {
            "video_id": "test-video-id-12345",
            "status": "completed",
            "video_url": "https://example.com/video.mp4"
        }
    }
