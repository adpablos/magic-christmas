"""Tests for API endpoints."""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock


class TestHealthEndpoint:
    """Tests for health check endpoint."""

    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "magicmessage-api"


class TestGenerateVideoEndpoint:
    """Tests for video generation endpoint."""

    def test_generate_video_success(self, client, sample_video_request):
        """Test successful video generation initiation."""
        response = client.post("/api/generate-video", json=sample_video_request)
        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data
        assert data["status"] == "pending"
        assert "message" in data

    def test_generate_video_invalid_character(self, client, sample_video_request):
        """Test video generation with invalid character."""
        sample_video_request["character"] = "invalid"
        response = client.post("/api/generate-video", json=sample_video_request)
        assert response.status_code == 422

    def test_generate_video_missing_fields(self, client):
        """Test video generation with missing required fields."""
        response = client.post("/api/generate-video", json={
            "character": "santa",
            "name": "Test"
            # Missing age, achievement, wish
        })
        assert response.status_code == 422

    def test_generate_video_invalid_age(self, client, sample_video_request):
        """Test video generation with invalid age."""
        sample_video_request["age"] = 0
        response = client.post("/api/generate-video", json=sample_video_request)
        assert response.status_code == 422

    def test_generate_video_name_too_long(self, client, sample_video_request):
        """Test video generation with name too long."""
        sample_video_request["name"] = "A" * 51
        response = client.post("/api/generate-video", json=sample_video_request)
        assert response.status_code == 422

    def test_generate_video_wisemen(self, client, sample_video_request_wisemen):
        """Test video generation with Wise Men character."""
        response = client.post("/api/generate-video", json=sample_video_request_wisemen)
        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data


class TestVideoStatusEndpoint:
    """Tests for video status endpoint."""

    def test_video_status_not_found(self, client):
        """Test status check for non-existent job."""
        response = client.get("/api/video-status/nonexistent-job-id")
        assert response.status_code == 404

    def test_video_status_pending(self, client, sample_video_request):
        """Test status check for pending job."""
        # First create a job
        create_response = client.post("/api/generate-video", json=sample_video_request)
        job_id = create_response.json()["job_id"]

        # Then check its status
        status_response = client.get(f"/api/video-status/{job_id}")
        assert status_response.status_code == 200
        data = status_response.json()
        assert data["job_id"] == job_id
        assert data["status"] in ["pending", "processing"]


class TestRootEndpoint:
    """Tests for root endpoint."""

    def test_root_endpoint(self, client):
        """Test root endpoint returns basic info."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert "status" in data
