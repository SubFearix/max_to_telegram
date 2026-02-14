import os
import sys
from dotenv import load_dotenv

load_dotenv()


def get_config() -> dict:
    """Load and validate configuration from environment variables."""
    max_bot_token = os.getenv("MAX_BOT_TOKEN", "")
    telegram_bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "")
    telegram_chat_id = os.getenv("TELEGRAM_CHAT_ID", "")

    missing = []
    if not max_bot_token:
        missing.append("MAX_BOT_TOKEN")
    if not telegram_bot_token:
        missing.append("TELEGRAM_BOT_TOKEN")
    if not telegram_chat_id:
        missing.append("TELEGRAM_CHAT_ID")

    if missing:
        print(
            f"Error: missing required environment variables: {', '.join(missing)}",
            file=sys.stderr,
        )
        print("Copy .env.example to .env and fill in your tokens.", file=sys.stderr)
        sys.exit(1)

    return {
        "max_bot_token": max_bot_token,
        "telegram_bot_token": telegram_bot_token,
        "telegram_chat_id": telegram_chat_id,
    }
