"""Email service for sending notifications via Resend."""

import logging
from pathlib import Path

import resend

from app.core.config import settings

logger = logging.getLogger(__name__)

# Template directory
TEMPLATES_DIR = Path(__file__).parent.parent / "templates" / "emails"


class EmailService:
    """Service for sending email notifications using Resend."""

    def __init__(self):
        """Initialize the email service."""
        resend.api_key = settings.resend_api_key

    def _send_email(self, payload: dict, email_type: str) -> dict:
        """
        Send an email via Resend or simulate delivery in tests.

        Args:
            payload: Resend API payload
            email_type: Human readable type for logging
        """
        if settings.is_test:
            recipient = payload.get("to", ["test@example.com"])[0]
            logger.info(
                "[TEST MODE] Skipping %s email send to %s. Payload subject: %s",
                email_type,
                recipient,
                payload.get("subject")
            )
            return {
                "id": f"test-{email_type}-{recipient}",
                "test_mode": True
            }

        return resend.Emails.send(payload)

    def _load_template(self, template_name: str) -> str:
        """
        Load an email template from the templates directory.

        Args:
            template_name: Name of the template file (e.g., 'confirmation.html')

        Returns:
            Template content as string

        Raises:
            FileNotFoundError: If template file doesn't exist
        """
        template_path = TEMPLATES_DIR / template_name
        try:
            return template_path.read_text()
        except FileNotFoundError:
            logger.error("Template %s not found at %s", template_name, template_path)
            raise

    def _render_template(self, template: str, **kwargs) -> str:
        """
        Render a template with the provided variables.

        Args:
            template: HTML template string
            **kwargs: Variables to substitute in the template

        Returns:
            Rendered HTML string
        """
        for key, value in kwargs.items():
            placeholder = f"{{{{{key}}}}}"
            template = template.replace(placeholder, str(value))
        return template

    def _status_url(self, job_id: str) -> str:
        """Build the public status page URL for a job."""
        base = (settings.app_base_url or "").strip().rstrip("/")
        placeholder_domains = {
            "https://yourdomain.com",
            "http://yourdomain.com",
            "yourdomain.com"
        }
        if base.lower() in placeholder_domains:
            base = ""

        if not base:
            base = "http://localhost:3000" if settings.is_development else "https://magicmessage.com"

        return f"{base}/video/{job_id}"

    async def send_confirmation_email(
        self,
        email: str,
        job_id: str,
        child_name: str
    ) -> dict:
        """
        Send confirmation email immediately after video request.

        Args:
            email: Parent's email address
            job_id: Unique job identifier
            child_name: Child's name

        Returns:
            Resend API response

        Raises:
            Exception: If email sending fails
        """
        try:
            template = self._load_template("confirmation.html")
            status_url = self._status_url(job_id)
            html_content = self._render_template(
                template,
                child_name=child_name,
                job_id=job_id,
                status_url=status_url
            )

            response = self._send_email({
                "from": settings.resend_from_email,
                "to": [email],
                "subject": f"✨ Creating magical video for {child_name}!",
                "html": html_content
            }, "confirmation")

            logger.info(
                "Sent confirmation email to %s for job %s (email_id: %s)",
                email,
                job_id,
                response.get("id")
            )
            return response

        except Exception as e:  # pylint: disable=broad-exception-caught
            logger.error("Failed to send confirmation email to %s: %s", email, e)
            raise

    async def send_completion_email(
        self,
        email: str,
        job_id: str,
        child_name: str,
        video_url: str
    ) -> dict:
        """
        Send completion email when video is ready.

        Args:
            email: Parent's email address
            job_id: Unique job identifier
            child_name: Child's name
            video_url: URL to the completed video

        Returns:
            Resend API response

        Raises:
            Exception: If email sending fails
        """
        try:
            template = self._load_template("completion.html")
            status_url = self._status_url(job_id)
            html_content = self._render_template(
                template,
                child_name=child_name,
                job_id=job_id,
                video_url=video_url,
                status_url=status_url
            )

            response = self._send_email({
                "from": settings.resend_from_email,
                "to": [email],
                "subject": f"🎄 {child_name}'s magical video is ready!",
                "html": html_content
            }, "completion")

            logger.info(
                "Sent completion email to %s for job %s (email_id: %s)",
                email,
                job_id,
                response.get("id")
            )
            return response

        except Exception as e:  # pylint: disable=broad-exception-caught
            logger.error("Failed to send completion email to %s: %s", email, e)
            raise

    def _default_failure_message(self, child_name: str) -> str:
        """Fallback parent-friendly failure message."""
        child_ref = child_name or "your child's"
        return (
            f"We ran into a hiccup while creating {child_ref} video. "
            "Please try again in a bit or reply to this email so we can help."
        )

    async def send_failure_email(
        self,
        email: str,
        job_id: str,
        child_name: str,
        error_message: str,
        user_message: str | None = None
    ) -> dict:
        """
        Send failure notification email.

        Args:
            email: Parent's email address
            job_id: Unique job identifier
            child_name: Child's name
            error_message: Description of what went wrong (for logs/support)
            user_message: Parent-friendly explanation to display in email

        Returns:
            Resend API response

        Raises:
            Exception: If email sending fails
        """
        # pylint: disable=too-many-arguments,too-many-positional-arguments
        try:
            logger.debug("Preparing failure email for job %s: %s", job_id, error_message)
            template = self._load_template("failure.html")
            status_url = self._status_url(job_id)
            html_content = self._render_template(
                template,
                child_name=child_name,
                job_id=job_id,
                user_message=user_message or self._default_failure_message(child_name),
                status_url=status_url
            )

            response = self._send_email({
                "from": settings.resend_from_email,
                "to": [email],
                "subject": f"Issue creating video for {child_name}",
                "html": html_content
            }, "failure")

            logger.info(
                "Sent failure email to %s for job %s (email_id: %s)",
                email,
                job_id,
                response.get("id")
            )
            return response

        except Exception as e:  # pylint: disable=broad-exception-caught
            logger.error("Failed to send failure email to %s: %s", email, e)
            raise
