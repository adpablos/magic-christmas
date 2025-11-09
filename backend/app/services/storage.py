"""Simple S3 storage for audio files."""

import logging

import boto3
from botocore.exceptions import ClientError

from app.core.config import settings

logger = logging.getLogger(__name__)


class StorageService:
    """Uploads audio files to S3 (optional)."""

    def __init__(self):
        self.bucket = settings.aws_bucket_name
        self.region = settings.aws_region
        self.s3 = self._init_client()

    def _init_client(self):
        """Initialize S3 client if credentials are available."""
        if settings.aws_access_key_id and settings.aws_secret_access_key:
            return boto3.client(
                's3',
                aws_access_key_id=settings.aws_access_key_id,
                aws_secret_access_key=settings.aws_secret_access_key,
                region_name=self.region
            )
        return None

    async def upload_audio(self, audio_bytes: bytes, filename: str) -> str | None:
        """Upload audio to S3, return URL or None."""
        if not self.s3:
            return None

        try:
            self.s3.put_object(
                Bucket=self.bucket,
                Key=filename,
                Body=audio_bytes,
                ContentType="audio/mpeg",
                ACL='public-read'
            )
            return f"https://{self.bucket}.s3.{self.region}.amazonaws.com/{filename}"
        except ClientError as e:
            logger.error("S3 upload failed: %s", e)
            return None
