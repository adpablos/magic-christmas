#!/usr/bin/env python3
"""
Script to register HeyGen webhook endpoint.

This script registers your webhook URL with HeyGen to receive notifications
when videos are completed or failed.

Usage:
    python scripts/register_heygen_webhook.py --url https://yourdomain.com/api/webhook/heygen

Requirements:
    - HEYGEN_API_KEY must be set in .env
    - Webhook URL must be publicly accessible (use ngrok for local development)
"""

import argparse
import asyncio
import sys
from pathlib import Path

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

import httpx

from app.core.config import settings


async def register_webhook(webhook_url: str, events: list[str] | None = None) -> dict:
    """
    Register webhook with HeyGen API.

    Args:
        webhook_url: Public URL to receive webhook notifications
        events: List of events to subscribe to (defaults to avatar video events)

    Returns:
        API response dictionary

    Raises:
        httpx.HTTPError: If registration fails
    """
    if events is None:
        events = ["avatar_video.success", "avatar_video.fail"]

    url = "https://api.heygen.com/v1/webhook/endpoint.add"

    headers = {
        "X-Api-Key": settings.heygen_api_key,
        "Content-Type": "application/json"
    }

    data = {
        "url": webhook_url,
        "events": events
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(url, json=data, headers=headers)
        response.raise_for_status()
        return response.json()


async def list_webhooks() -> dict:
    """
    List all registered webhooks.

    Returns:
        API response with webhook list
    """
    url = "https://api.heygen.com/v1/webhook/endpoint.list"

    headers = {
        "X-Api-Key": settings.heygen_api_key,
        "Accept": "application/json"
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(url, headers=headers)
        response.raise_for_status()
        return response.json()


async def delete_webhook(webhook_id: str) -> dict:
    """
    Delete a registered webhook.

    Args:
        webhook_id: ID of the webhook to delete

    Returns:
        API response
    """
    url = f"https://api.heygen.com/v1/webhook/endpoint.delete?endpoint_id={webhook_id}"

    headers = {
        "X-Api-Key": settings.heygen_api_key,
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.delete(url, headers=headers)
        response.raise_for_status()
        return response.json()


def print_success(message: str):
    """Print success message in green."""
    print(f"\033[92m✓ {message}\033[0m")


def print_error(message: str):
    """Print error message in red."""
    print(f"\033[91m✗ {message}\033[0m")


def print_info(message: str):
    """Print info message in blue."""
    print(f"\033[94mℹ {message}\033[0m")


async def main():
    """Main function."""
    parser = argparse.ArgumentParser(
        description="Manage HeyGen webhook registrations"
    )
    parser.add_argument(
        "--url",
        help="Webhook URL to register (e.g., https://yourdomain.com/api/webhook/heygen)"
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all registered webhooks"
    )
    parser.add_argument(
        "--delete",
        metavar="WEBHOOK_ID",
        help="Delete a webhook by ID"
    )
    parser.add_argument(
        "--events",
        nargs="+",
        default=["avatar_video.success", "avatar_video.fail"],
        help="Events to subscribe to (default: avatar_video.success avatar_video.fail)"
    )

    args = parser.parse_args()

    # Validate API key
    if not settings.heygen_api_key:
        print_error("HEYGEN_API_KEY not found in environment variables")
        print_info("Please set HEYGEN_API_KEY in your .env file")
        sys.exit(1)

    print_info(f"Using HeyGen API key: {settings.heygen_api_key[:8]}...")

    try:
        # List webhooks
        if args.list or (not args.url and not args.delete):
            print_info("Fetching registered webhooks...")
            result = await list_webhooks()

            if "data" in result and isinstance(result["data"], list):
                webhooks = result["data"]
                if webhooks:
                    print_success(f"Found {len(webhooks)} registered webhook(s):\n")
                    for webhook in webhooks:
                        print(f"  ID: {webhook.get('endpoint_id')}")
                        print(f"  URL: {webhook.get('url')}")
                        print(f"  Events: {', '.join(webhook.get('events', []))}")
                        print(f"  Status: {webhook.get('status')}")
                        print(f"  Created: {webhook.get('created_at')}")
                        print(f"  Secret: {webhook.get('secret')}")
                        print()
                else:
                    print_info("No webhooks registered yet")
            else:
                print_info("No webhooks found")

        # Delete webhook
        if args.delete:
            print_info(f"Deleting webhook {args.delete}...")
            result = await delete_webhook(args.delete)
            print_success(f"Webhook deleted: {result}")

        # Register new webhook
        if args.url:
            print_info(f"Registering webhook URL: {args.url}")
            print_info(f"Events: {', '.join(args.events)}")

            # Validate URL format
            if not args.url.startswith(("http://", "https://")):
                print_error("Webhook URL must start with http:// or https://")
                sys.exit(1)

            if "localhost" in args.url or "127.0.0.1" in args.url:
                print_error("Webhook URL must be publicly accessible")
                print_info("For local development, use ngrok or smee.io:")
                print_info("  ngrok http 8000")
                print_info("  Then use the ngrok URL (e.g., https://abc123.ngrok.io/api/webhook/heygen)")
                sys.exit(1)

            result = await register_webhook(args.url, args.events)

            if result.get("code") == 100:  # Success code
                webhook_data = result.get("data", {})
                webhook_id = webhook_data.get("id")
                secret = webhook_data.get("secret")

                print_success("Webhook registered successfully!\n")
                print(f"  Webhook ID: {webhook_id}")
                print(f"  URL: {args.url}")
                print(f"  Events: {', '.join(args.events)}")

                if secret:
                    print("\n  \033[93m⚠️  IMPORTANT: Save this secret!\033[0m")
                    print(f"  Webhook Secret: {secret}")
                    print("\n  Add this to your .env file:")
                    print(f"  HEYGEN_WEBHOOK_SECRET={secret}\n")
            else:
                print_error(f"Registration failed: {result}")

    except httpx.HTTPStatusError as e:
        print_error(f"HTTP Error: {e.response.status_code}")
        print_error(f"Response: {e.response.text}")
        sys.exit(1)
    except Exception as e:
        print_error(f"Error: {type(e).__name__}: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
