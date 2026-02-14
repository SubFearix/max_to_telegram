import html
import logging
from typing import Any

from bot.telegram_forwarder import TelegramForwarder

logger = logging.getLogger(__name__)


def format_message(update: dict[str, Any]) -> str | None:
    """Format a Max messenger update into a text suitable for Telegram.

    Returns ``None`` when the update does not contain a forwardable message.
    """
    update_type = update.get("update_type")

    if update_type == "message_created":
        return _format_message_created(update)

    if update_type == "bot_added":
        chat = update.get("chat", {})
        chat_title = chat.get("title", "Unknown chat")
        return f"🤖 Bot was added to chat <b>{html.escape(chat_title)}</b>"

    if update_type == "bot_removed":
        chat = update.get("chat", {})
        chat_title = chat.get("title", "Unknown chat")
        return f"🤖 Bot was removed from chat <b>{html.escape(chat_title)}</b>"

    return None


def _format_message_created(update: dict[str, Any]) -> str | None:
    """Format a ``message_created`` update."""
    message = update.get("message", {})
    sender = message.get("sender", {})
    body = message.get("body", {})
    recipient = message.get("recipient", {})

    sender_name = sender.get("name", "Unknown")
    text = body.get("text", "")

    chat_id = recipient.get("chat_id")
    chat_type = recipient.get("chat_type", "")

    parts: list[str] = []

    # Header
    header = f"<b>{html.escape(sender_name)}</b>"
    if chat_type in ("chat", "channel"):
        header += f" in <i>{html.escape(str(chat_id))}</i>"
    parts.append(header)

    # Text body
    if text:
        parts.append("")
        parts.append(html.escape(text))

    # Attachments summary
    attachments = body.get("attachments", [])
    for att in attachments:
        att_type = att.get("type", "unknown")
        if att_type == "image":
            url = att.get("payload", {}).get("url", "")
            parts.append(f"\n📷 <a href=\"{html.escape(url)}\">Photo</a>" if url else "\n📷 Photo")
        elif att_type == "video":
            parts.append("\n🎥 Video")
        elif att_type == "file":
            filename = att.get("payload", {}).get("filename", "file")
            parts.append(f"\n📎 {html.escape(filename)}")
        elif att_type == "sticker":
            parts.append("\n🏷️ Sticker")
        elif att_type == "contact":
            parts.append("\n👤 Contact")
        elif att_type == "location":
            parts.append("\n📍 Location")
        else:
            parts.append(f"\n📦 {html.escape(att_type)}")

    result = "\n".join(parts).strip()
    return result if result else None


async def handle_update(
    update: dict[str, Any],
    forwarder: TelegramForwarder,
) -> None:
    """Process a single Max update and forward it to Telegram."""
    text = format_message(update)
    if text is None:
        logger.debug("Skipping update type: %s", update.get("update_type"))
        return

    try:
        await forwarder.send_message(text)
        logger.info("Forwarded message to Telegram")
    except Exception:
        logger.exception("Failed to forward message to Telegram")
