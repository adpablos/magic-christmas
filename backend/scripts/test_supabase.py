#!/usr/bin/env python3
"""
Test Supabase connection and table setup.

Usage:
    python scripts/test_supabase.py
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

# Load environment variables from .env file
from dotenv import load_dotenv

env_path = backend_dir / ".env"
load_dotenv(env_path)

from app.services.supabase_service import SupabaseService


async def test_supabase():
    """Test Supabase connection."""
    print("🧪 Testing Supabase connection...\n")

    try:
        service = SupabaseService()
        print("✓ Supabase client initialized")

        # Test creating a job
        print("\n📝 Creating test job...")
        test_job = await service.create_job(
            job_id="test-123-456",
            email="test@example.com",
            request_data={
                "character": "santa",
                "name": "Test Child",
                "age": 7,
                "achievement": "test achievement",
                "wish": "test wish",
                "tone": "warm"
            }
        )
        print(f"✓ Test job created: {test_job['id']}")

        # Test retrieving the job
        print("\n📖 Retrieving test job...")
        retrieved_job = await service.get_job("test-123-456")
        if retrieved_job:
            print("✓ Job retrieved successfully")
            print(f"  Status: {retrieved_job['status']}")
            print(f"  Email: {retrieved_job['email']}")
        else:
            print("✗ Failed to retrieve job")

        # Test updating job status
        print("\n🔄 Updating job status...")
        await service.update_job_status(
            job_id="test-123-456",
            status="processing",
            heygen_video_id="test-heygen-id"
        )
        print("✓ Job status updated to 'processing'")

        # Test getting jobs by email
        print("\n📧 Getting jobs by email...")
        jobs = await service.get_jobs_by_email("test@example.com")
        print(f"✓ Found {len(jobs)} job(s) for test@example.com")

        # Clean up - mark as completed
        print("\n🧹 Cleaning up test job...")
        await service.update_job_status(
            job_id="test-123-456",
            status="completed",
            video_url="https://example.com/test-video.mp4"
        )
        print("✓ Test job marked as completed")

        print("\n" + "="*50)
        print("✅ All Supabase tests passed!")
        print("="*50)
        print("\nYour Supabase is configured correctly! 🎉")

    except Exception as e:
        print(f"\n❌ Error: {type(e).__name__}: {str(e)}")
        print("\nPlease check:")
        print("1. SUPABASE_URL is correct in .env")
        print("2. SUPABASE_KEY is correct in .env")
        print("3. video_jobs table exists in Supabase")
        print("4. Table has correct schema (run SQL from setup guide)")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(test_supabase())
