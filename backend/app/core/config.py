"""Application configuration using Pydantic settings."""

import os

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)

    # Application
    environment: str = "development"
    debug: bool = True
    log_level: str = "INFO"
    cors_origins: str = "http://localhost:3000"
    app_base_url: str = ""

    # OpenAI
    openai_api_key: str

    # Supabase
    supabase_url: str
    supabase_key: str

    # Resend
    resend_api_key: str
    resend_from_email: str = "MagicMessage <noreply@yourdomain.com>"

    # HeyGen Webhook
    heygen_webhook_secret: str = ""

    # ElevenLabs
    elevenlabs_api_key: str
    elevenlabs_voice_id_santa: str = ""

    # HeyGen
    heygen_api_key: str
    heygen_talking_photo_id_santa: str = ""

    # AWS S3 (Optional)
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""
    aws_bucket_name: str = "magicmessage-videos"
    aws_region: str = "us-east-1"

    # Video Settings
    max_video_duration: int = 90
    video_quality: str = "1080p"

    @property
    def cors_origins_list(self) -> list[str]:
        """Convert CORS origins string to list."""
        return [origin.strip() for origin in self.cors_origins.split(",")]

    @property
    def is_development(self) -> bool:
        """Return True when running in development."""
        return self.environment.lower() == "development"

    @property
    def is_test(self) -> bool:
        """Return True when running under a test environment."""
        env = self.environment.lower()
        return env == "test" or bool(os.getenv("PYTEST_CURRENT_TEST"))


settings = Settings()
