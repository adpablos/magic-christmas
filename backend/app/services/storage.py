"""Simple S3 storage for audio files."""

import logging

import boto3
from botocore.exceptions import ClientError

from app.core.config import settings

logger = logging.getLogger(__name__)


class StorageService:
    """Uploads audio files to S3 (optional)."""
    # pylint: disable=too-few-public-methods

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
            logger.debug("S3 client not initialized (missing AWS credentials)")
            return None

        try:
            self.s3.put_object(
                Bucket=self.bucket,
                Key=filename,
                Body=audio_bytes,
                ContentType="audio/mpeg"
                # ACL removed - use bucket policy for public access instead
            )
            url = f"https://{self.bucket}.s3.{self.region}.amazonaws.com/{filename}"
            logger.info("S3 upload successful: %s", url)
            return url
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            logger.error(
                "S3 upload failed - Code: %s, Message: %s, Bucket: %s, File: %s",
                error_code,
                error_message,
                self.bucket,
                filename
            )
            return None
        except Exception as e:  # pylint: disable=broad-exception-caught
            logger.error("S3 upload failed with unexpected error: %s", str(e), exc_info=True)
            return None
