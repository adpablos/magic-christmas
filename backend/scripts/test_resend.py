#!/usr/bin/env python3
"""
Test Resend email service.

Usage:
    python scripts/test_resend.py your-email@example.com
"""

import asyncio
import sys
from pathlib import Path

from dotenv import load_dotenv

# Add parent directory to path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

# Load environment variables from .env file before importing settings
env_path = backend_dir / ".env"
load_dotenv(env_path)

from app.core.config import settings
from app.services.email_service import EmailService


async def test_resend(recipient_email: str):
    """Test Resend email service."""
    print("📧 Testing Resend email service...\n")

    print(f"FROM: {settings.resend_from_email}")
    print(f"TO: {recipient_email}")
    print()

    try:
        service = EmailService()
        print("✓ Email service initialized\n")

        # Test 1: Confirmation email
        print("📨 Sending confirmation email...")
        response1 = await service.send_confirmation_email(
            email=recipient_email,
            job_id="test-job-123",
            child_name="Test Child"
        )
        print("✓ Confirmation email sent!")
        print(f"  Email ID: {response1.get('id')}")
        print()

        # Test 2: Completion email
        print("📨 Sending completion email...")
        response2 = await service.send_completion_email(
            email=recipient_email,
            job_id="test-job-123",
            child_name="Test Child",
            video_url="https://example.com/test-video.mp4"
        )
        print("✓ Completion email sent!")
        print(f"  Email ID: {response2.get('id')}")
        print()

        # Test 3: Failure email
        print("📨 Sending failure email...")
        response3 = await service.send_failure_email(
            email=recipient_email,
            job_id="test-job-123",
            child_name="Test Child",
            error_message="This is a test error message"
        )
        print("✓ Failure email sent!")
        print(f"  Email ID: {response3.get('id')}")
        print()

        print("="*50)
        print("✅ All email tests passed!")
        print("="*50)
        print(f"\n📬 Check your inbox at {recipient_email}")
        print("   You should receive 3 test emails!")
        print("\nNote: If using onboarding@resend.dev, emails only go")
        print("      to the email address registered with Resend.")

    except Exception as e:
        print(f"\n❌ Error: {type(e).__name__}: {str(e)}")
        print("\nPlease check:")
        print("1. RESEND_API_KEY is correct in .env")
        print("2. RESEND_FROM_EMAIL is correct in .env")
        print("3. If using custom domain, DNS records are configured")
        print("4. If using onboarding@resend.dev, recipient must be")
        print("   the same email registered with Resend")
        sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scripts/test_resend.py your-email@example.com")
        print("\nExample:")
        print("  python scripts/test_resend.py parent@example.com")
        sys.exit(1)

    recipient = sys.argv[1]
    asyncio.run(test_resend(recipient))
