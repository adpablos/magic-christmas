"""Video generation data models."""

from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class Character(str, Enum):
    """Available character options."""
    SANTA = "santa"


class Tone(str, Enum):
    """Message tone options."""
    WARM = "warm"
    CHEERFUL = "cheerful"
    GENTLE = "gentle"


class VideoStatus(str, Enum):
    """Video generation status."""
    PENDING = "pending"
    PROCESSING = "processing"
    DONE = "done"
    ERROR = "error"


class VideoRequest(BaseModel):
    """Request model for video generation."""

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "character": "santa",
            "name": "María",
            "age": 7,
            "achievement": "learned to ride a bike without training wheels",
            "wish": "wants a dollhouse with furniture",
            "email": "parent@example.com",
            "tone": "warm",
            "message": "She has been very helpful with her little brother this year"
        }
    })

    character: Character = Field(default=Character.SANTA, description="Character for the video (santa)")
    name: str = Field(..., min_length=1, max_length=50, description="Child's name")
    age: int = Field(..., ge=1, le=18, description="Child's age")
    achievement: str = Field(..., min_length=1, max_length=200, description="Child's recent achievement")
    wish: str = Field(..., min_length=1, max_length=200, description="Child's Christmas wish")
    email: EmailStr = Field(..., description="Parent's email for video notification")
    tone: Tone = Field(default=Tone.WARM, description="Message tone")
    message: str | None = Field(default=None, max_length=500, description="Optional message from parents")

    @field_validator('name')
    @classmethod
    def validate_name(cls, v: str) -> str:
        """Validate and clean the name."""
        return v.strip()

    @field_validator('achievement', 'wish')
    @classmethod
    def validate_text_fields(cls, v: str) -> str:
        """Validate and clean text fields."""
        return v.strip()


class VideoResponse(BaseModel):
    """Response model for video generation initiation."""

    job_id: str = Field(..., description="Unique job identifier")
    status: VideoStatus = Field(..., description="Current status of the video generation")
    message: str = Field(default="Video generation started", description="Status message")


class VideoStatusResponse(BaseModel):
    """Response model for video status check."""

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "job_id": "550e8400-e29b-41d4-a716-446655440000",
            "status": "done",
            "video_url": "https://example.com/videos/550e8400.mp4",
            "error": None,
            "progress": 100
        }
    })

    job_id: str = Field(..., description="Job identifier")
    status: VideoStatus = Field(..., description="Current status")
    video_url: str | None = Field(default=None, description="URL to the generated video (when done)")
    error: str | None = Field(default=None, description="Error message if failed")
    progress: int | None = Field(default=None, ge=0, le=100, description="Progress percentage")


class JobDetailResponse(BaseModel):
    """Detailed job information for status page."""

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "job_id": "550e8400-e29b-41d4-a716-446655440000",
            "status": "processing",
            "child_name": "Lucas",
            "video_url": None,
            "error": None,
            "created_at": "2024-11-15T21:00:00Z",
            "completed_at": None,
            "request_data": {
                "name": "Lucas",
                "age": 6,
                "achievement": "learned to read",
                "wish": "wants a rocket ship",
                "email": "parent@example.com"
            }
        }
    })

    job_id: str = Field(..., description="Job identifier")
    status: VideoStatus = Field(..., description="Current status")
    child_name: str | None = Field(default=None, description="Child's name")
    video_url: str | None = Field(default=None, description="URL to the generated video (when ready)")
    error: str | None = Field(default=None, description="Error message if failed")
    created_at: str | None = Field(default=None, description="Job creation timestamp")
    completed_at: str | None = Field(default=None, description="Completion timestamp")
    request_data: dict[str, Any] | None = Field(default=None, description="Original request payload")
