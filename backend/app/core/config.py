"""Application configuration using Pydantic settings."""

from typing import List
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    environment: str = "development"
    debug: bool = True
    cors_origins: str = "http://localhost:3000"

    # ElevenLabs
    elevenlabs_api_key: str
    elevenlabs_voice_id_santa: str = ""
    elevenlabs_voice_id_wiseman: str = ""

    # HeyGen
    heygen_api_key: str
    heygen_avatar_id_santa: str = ""
    heygen_avatar_id_wiseman: str = ""

    # AWS S3 (Optional)
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""
    aws_bucket_name: str = "magicmessage-videos"
    aws_region: str = "us-east-1"

    # Video Settings
    max_video_duration: int = 90
    video_quality: str = "1080p"

    @property
    def cors_origins_list(self) -> List[str]:
        """Convert CORS origins string to list."""
        return [origin.strip() for origin in self.cors_origins.split(",")]

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
