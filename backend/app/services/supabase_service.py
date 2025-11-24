"""Supabase service for persistent job storage."""

import logging
from datetime import datetime
from typing import Any

from supabase import Client, create_client

from app.core.config import settings

logger = logging.getLogger(__name__)


class SupabaseService:
    """Service for managing video jobs in Supabase."""

    _memory_store: dict[str, dict[str, Any]] = {}

    def __init__(self):
        """Initialize the Supabase client."""
        self.use_memory = settings.is_test
        self.client: Client | None = None

        if not self.use_memory:
            try:
                self.client = create_client(
                    settings.supabase_url,
                    settings.supabase_key
                )
            except Exception as exc:  # pylint: disable=broad-exception-caught
                logger.warning(
                    "Failed to initialize Supabase client (%s). Falling back to in-memory store.",
                    exc
                )
                self.use_memory = True

    async def create_job(
        self,
        job_id: str,
        email: str,
        request_data: dict[str, Any]
    ) -> dict[str, Any]:
        """
        Create a new video job in the database.

        Args:
            job_id: Unique job identifier
            email: User's email address
            request_data: Complete VideoRequest data as dict

        Returns:
            Created job record

        Raises:
            Exception: If database operation fails
        """
        try:
            job_record = {
                "id": job_id,
                "email": email,
                "status": "pending",
                "request_data": request_data,
                "created_at": datetime.utcnow().isoformat()
            }

            if self.use_memory or not self.client:
                SupabaseService._memory_store[job_id] = job_record
                return job_record

            response = self.client.table("video_jobs").insert(job_record).execute()
            logger.info("Created job %s for email %s", job_id, email)
            return response.data[0]

        except Exception as e:  # pylint: disable=broad-exception-caught
            logger.error("Failed to create job %s: %s", job_id, e)
            raise

    async def update_job_status(
        self,
        job_id: str,
        status: str,
        **kwargs
    ) -> dict[str, Any]:
        """
        Update job status and optional fields.

        Args:
            job_id: Job identifier
            status: New status (pending/processing/completed/failed)
            **kwargs: Additional fields to update (video_url, error_message, heygen_video_id, etc.)

        Returns:
            Updated job record

        Raises:
            Exception: If database operation fails
        """
        try:
            update_data = {"status": status}

            # Add optional fields if provided
            if "video_url" in kwargs:
                update_data["video_url"] = kwargs["video_url"]
            if "error_message" in kwargs:
                update_data["error_message"] = kwargs["error_message"]
            if "heygen_video_id" in kwargs:
                update_data["heygen_video_id"] = kwargs["heygen_video_id"]

            # Set completed_at timestamp when job completes
            if status == "completed":
                update_data["completed_at"] = datetime.utcnow().isoformat()

            if self.use_memory or not self.client:
                job = SupabaseService._memory_store.get(job_id)
                if not job:
                    logger.warning("Job %s not found in memory store", job_id)
                    return {}
                job.update(update_data)
                SupabaseService._memory_store[job_id] = job
                return job

            response = (
                self.client.table("video_jobs")
                .update(update_data)
                .eq("id", job_id)
                .execute()
            )

            logger.info("Updated job %s to status %s", job_id, status)
            return response.data[0] if response.data else {}

        except Exception as e:  # pylint: disable=broad-exception-caught
            logger.error("Failed to update job %s: %s", job_id, e)
            raise

    async def get_job(self, job_id: str) -> dict[str, Any] | None:
        """
        Retrieve job by ID.

        Args:
            job_id: Job identifier

        Returns:
            Job record or None if not found
        """
        try:
            if self.use_memory or not self.client:
                return SupabaseService._memory_store.get(job_id)

            response = (
                self.client.table("video_jobs")
                .select("*")
                .eq("id", job_id)
                .execute()
            )

            if response.data:
                return response.data[0]
            return None

        except Exception as e:  # pylint: disable=broad-exception-caught
            logger.error("Failed to retrieve job %s: %s", job_id, e)
            return None

    async def get_jobs_by_email(
        self,
        email: str,
        limit: int = 10
    ) -> list[dict[str, Any]]:
        """
        Get all jobs for a specific email.

        Args:
            email: User's email address
            limit: Maximum number of jobs to return

        Returns:
            List of job records
        """
        try:
            if self.use_memory or not self.client:
                jobs = [
                    job for job in SupabaseService._memory_store.values()
                    if job.get("email") == email
                ]
                return sorted(
                    jobs,
                    key=lambda j: j.get("created_at", ""),
                    reverse=True
                )[:limit]

            response = (
                self.client.table("video_jobs")
                .select("*")
                .eq("email", email)
                .order("created_at", desc=True)
                .limit(limit)
                .execute()
            )

            return response.data

        except Exception as e:  # pylint: disable=broad-exception-caught
            logger.error("Failed to retrieve jobs for email %s: %s", email, e)
            return []

    async def delete_expired_jobs(self, days: int = 30) -> int:
        """
        Delete jobs older than specified days.

        Args:
            days: Age threshold in days

        Returns:
            Number of deleted jobs
        """
        try:
            # Note: This would typically be done via a Supabase edge function or cron job
            # For now, we'll delete based on expires_at field
            if self.use_memory or not self.client:
                # In-memory cleanup: remove entries older than threshold
                cutoff = datetime.utcnow().timestamp() - (days * 86400)
                to_delete = []
                for job_id, job in SupabaseService._memory_store.items():
                    created = job.get("created_at")
                    if not created:
                        continue
                    try:
                        created_ts = datetime.fromisoformat(created).timestamp()
                    except ValueError:
                        continue
                    if created_ts < cutoff:
                        to_delete.append(job_id)

                for job_id in to_delete:
                    SupabaseService._memory_store.pop(job_id, None)

                logger.info("Deleted %d expired jobs from memory", len(to_delete))
                return len(to_delete)

            response = (
                self.client.table("video_jobs")
                .delete()
                .lt("expires_at", datetime.utcnow().isoformat())
                .execute()
            )

            deleted_count = len(response.data) if response.data else 0
            logger.info("Deleted %d expired jobs", deleted_count)
            return deleted_count

        except Exception as e:  # pylint: disable=broad-exception-caught
            logger.error("Failed to delete expired jobs: %s", e)
            return 0
