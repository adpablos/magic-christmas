"""Storage service for video files (AWS S3)."""

from typing import Optional

import boto3
from botocore.exceptions import ClientError

from app.core.config import settings


class StorageService:
    """Service for storing and retrieving video files."""

    def __init__(self):
        """Initialize the storage service."""
        self.bucket_name = settings.aws_bucket_name
        self.region = settings.aws_region

        # Only initialize S3 client if credentials are provided
        if settings.aws_access_key_id and settings.aws_secret_access_key:
            self.s3_client = boto3.client(
                's3',
                aws_access_key_id=settings.aws_access_key_id,
                aws_secret_access_key=settings.aws_secret_access_key,
                region_name=self.region
            )
        else:
            self.s3_client = None

    async def upload_file(
        self,
        file_path: str,
        object_name: Optional[str] = None,
        content_type: str = "video/mp4"
    ) -> Optional[str]:
        """
        Upload a file to S3.

        Args:
            file_path: Path to the file to upload
            object_name: S3 object name. If not specified, file_path is used
            content_type: MIME type of the file

        Returns:
            Public URL of the uploaded file, or None if upload failed
        """
        if not self.s3_client:
            return None

        if object_name is None:
            object_name = file_path.split('/')[-1]

        try:
            self.s3_client.upload_file(
                file_path,
                self.bucket_name,
                object_name,
                ExtraArgs={
                    'ContentType': content_type,
                    'ACL': 'public-read'
                }
            )

            url = f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{object_name}"
            return url

        except ClientError as e:
            print(f"Error uploading file to S3: {e}")
            return None

    async def upload_bytes(
        self,
        file_bytes: bytes,
        object_name: str,
        content_type: str = "video/mp4"
    ) -> Optional[str]:
        """
        Upload bytes to S3.

        Args:
            file_bytes: File content as bytes
            object_name: S3 object name
            content_type: MIME type of the file

        Returns:
            Public URL of the uploaded file, or None if upload failed
        """
        if not self.s3_client:
            return None

        try:
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=object_name,
                Body=file_bytes,
                ContentType=content_type,
                ACL='public-read'
            )

            url = f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{object_name}"
            return url

        except ClientError as e:
            print(f"Error uploading bytes to S3: {e}")
            return None

    async def delete_file(self, object_name: str) -> bool:
        """
        Delete a file from S3.

        Args:
            object_name: S3 object name to delete

        Returns:
            True if successful, False otherwise
        """
        if not self.s3_client:
            return False

        try:
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=object_name
            )
            return True

        except ClientError as e:
            print(f"Error deleting file from S3: {e}")
            return False

    async def generate_presigned_url(
        self,
        object_name: str,
        expiration: int = 3600
    ) -> Optional[str]:
        """
        Generate a presigned URL for temporary access to a file.

        Args:
            object_name: S3 object name
            expiration: Time in seconds for the URL to remain valid

        Returns:
            Presigned URL, or None if generation failed
        """
        if not self.s3_client:
            return None

        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': self.bucket_name,
                    'Key': object_name
                },
                ExpiresIn=expiration
            )
            return url

        except ClientError as e:
            print(f"Error generating presigned URL: {e}")
            return None
