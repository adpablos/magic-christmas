"""Video generation data models."""

from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, field_validator


class Character(str, Enum):
    """Available character options."""
    SANTA = "santa"
    WISEMEN = "wisemen"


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

    character: Character = Field(..., description="Character for the video (santa or wisemen)")
    name: str = Field(..., min_length=1, max_length=50, description="Child's name")
    age: int = Field(..., ge=1, le=18, description="Child's age")
    achievement: str = Field(..., min_length=1, max_length=200, description="Child's recent achievement")
    wish: str = Field(..., min_length=1, max_length=200, description="Child's Christmas wish")
    tone: Tone = Field(default=Tone.WARM, description="Message tone")
    message: Optional[str] = Field(default=None, max_length=500, description="Optional message from parents")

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

    class Config:
        json_schema_extra = {
            "example": {
                "character": "santa",
                "name": "María",
                "age": 7,
                "achievement": "learned to ride a bike without training wheels",
                "wish": "wants a dollhouse with furniture",
                "tone": "warm",
                "message": "She has been very helpful with her little brother this year"
            }
        }


class VideoResponse(BaseModel):
    """Response model for video generation initiation."""

    job_id: str = Field(..., description="Unique job identifier")
    status: VideoStatus = Field(..., description="Current status of the video generation")
    message: str = Field(default="Video generation started", description="Status message")


class VideoStatusResponse(BaseModel):
    """Response model for video status check."""

    job_id: str = Field(..., description="Job identifier")
    status: VideoStatus = Field(..., description="Current status")
    video_url: Optional[str] = Field(default=None, description="URL to the generated video (when done)")
    error: Optional[str] = Field(default=None, description="Error message if failed")
    progress: Optional[int] = Field(default=None, ge=0, le=100, description="Progress percentage")

    class Config:
        json_schema_extra = {
            "example": {
                "job_id": "550e8400-e29b-41d4-a716-446655440000",
                "status": "done",
                "video_url": "https://example.com/videos/550e8400.mp4",
                "error": None,
                "progress": 100
            }
        }
