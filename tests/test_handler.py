"""Tests for bot.handler — message formatting and forwarding logic."""

from unittest.mock import AsyncMock, patch

import pytest

from bot.handler import format_message, handle_update


# ---------------------------------------------------------------------------
# format_message tests
# ---------------------------------------------------------------------------


class TestFormatMessageCreated:
    """Tests for ``message_created`` update formatting."""

    def test_basic_text_message(self):
        update = {
            "update_type": "message_created",
            "message": {
                "sender": {"name": "Alice"},
                "body": {"text": "Hello, world!"},
                "recipient": {"chat_type": "dialog"},
            },
        }
        result = format_message(update)
        assert result is not None
        assert "<b>Alice</b>" in result
        assert "Hello, world!" in result

    def test_message_in_group_chat(self):
        update = {
            "update_type": "message_created",
            "message": {
                "sender": {"name": "Bob"},
                "body": {"text": "Hi everyone"},
                "recipient": {"chat_id": 12345, "chat_type": "chat"},
            },
        }
        result = format_message(update)
        assert result is not None
        assert "<b>Bob</b>" in result
        assert "12345" in result
        assert "Hi everyone" in result

    def test_message_with_image_attachment(self):
        update = {
            "update_type": "message_created",
            "message": {
                "sender": {"name": "Carol"},
                "body": {
                    "text": "Look at this",
                    "attachments": [
                        {
                            "type": "image",
                            "payload": {"url": "https://example.com/img.jpg"},
                        }
                    ],
                },
                "recipient": {"chat_type": "dialog"},
            },
        }
        result = format_message(update)
        assert result is not None
        assert "📷" in result
        assert "https://example.com/img.jpg" in result

    def test_message_with_file_attachment(self):
        update = {
            "update_type": "message_created",
            "message": {
                "sender": {"name": "Dave"},
                "body": {
                    "text": "",
                    "attachments": [
                        {
                            "type": "file",
                            "payload": {"filename": "report.pdf"},
                        }
                    ],
                },
                "recipient": {"chat_type": "dialog"},
            },
        }
        result = format_message(update)
        assert result is not None
        assert "📎" in result
        assert "report.pdf" in result

    def test_empty_message_returns_none(self):
        update = {
            "update_type": "message_created",
            "message": {
                "sender": {},
                "body": {},
                "recipient": {},
            },
        }
        result = format_message(update)
        # Should still contain sender "Unknown"
        assert result is not None
        assert "Unknown" in result

    def test_html_escaping(self):
        update = {
            "update_type": "message_created",
            "message": {
                "sender": {"name": "<script>alert(1)</script>"},
                "body": {"text": "a < b & c > d"},
                "recipient": {"chat_type": "dialog"},
            },
        }
        result = format_message(update)
        assert result is not None
        assert "<script>" not in result
        assert "&lt;script&gt;" in result
        assert "a &lt; b &amp; c &gt; d" in result


class TestFormatBotEvents:
    """Tests for bot_added / bot_removed events."""

    def test_bot_added(self):
        update = {
            "update_type": "bot_added",
            "chat": {"title": "My Group"},
        }
        result = format_message(update)
        assert result is not None
        assert "added" in result.lower()
        assert "My Group" in result

    def test_bot_removed(self):
        update = {
            "update_type": "bot_removed",
            "chat": {"title": "Old Group"},
        }
        result = format_message(update)
        assert result is not None
        assert "removed" in result.lower()
        assert "Old Group" in result

    def test_unknown_update_type_returns_none(self):
        update = {"update_type": "some_unknown_type"}
        assert format_message(update) is None

    def test_missing_update_type_returns_none(self):
        update = {}
        assert format_message(update) is None


# ---------------------------------------------------------------------------
# handle_update tests
# ---------------------------------------------------------------------------


class TestHandleUpdate:
    """Tests for the handle_update coroutine."""

    @pytest.mark.asyncio
    async def test_forwards_message_to_telegram(self):
        forwarder = AsyncMock()
        forwarder.send_message = AsyncMock()

        update = {
            "update_type": "message_created",
            "message": {
                "sender": {"name": "Eve"},
                "body": {"text": "Test message"},
                "recipient": {"chat_type": "dialog"},
            },
        }

        await handle_update(update, forwarder)
        forwarder.send_message.assert_awaited_once()
        call_text = forwarder.send_message.call_args[0][0]
        assert "Eve" in call_text
        assert "Test message" in call_text

    @pytest.mark.asyncio
    async def test_skips_unknown_update(self):
        forwarder = AsyncMock()
        forwarder.send_message = AsyncMock()

        update = {"update_type": "unknown_event"}

        await handle_update(update, forwarder)
        forwarder.send_message.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_handles_telegram_error_gracefully(self):
        forwarder = AsyncMock()
        forwarder.send_message = AsyncMock(side_effect=Exception("API error"))

        update = {
            "update_type": "message_created",
            "message": {
                "sender": {"name": "Frank"},
                "body": {"text": "Hello"},
                "recipient": {"chat_type": "dialog"},
            },
        }

        # Should not raise
        await handle_update(update, forwarder)
        forwarder.send_message.assert_awaited_once()


class TestFormatAttachmentTypes:
    """Tests for various attachment types."""

    def test_video_attachment(self):
        update = {
            "update_type": "message_created",
            "message": {
                "sender": {"name": "User"},
                "body": {
                    "text": "",
                    "attachments": [{"type": "video"}],
                },
                "recipient": {"chat_type": "dialog"},
            },
        }
        result = format_message(update)
        assert "🎥" in result

    def test_sticker_attachment(self):
        update = {
            "update_type": "message_created",
            "message": {
                "sender": {"name": "User"},
                "body": {
                    "text": "",
                    "attachments": [{"type": "sticker"}],
                },
                "recipient": {"chat_type": "dialog"},
            },
        }
        result = format_message(update)
        assert "🏷️" in result

    def test_location_attachment(self):
        update = {
            "update_type": "message_created",
            "message": {
                "sender": {"name": "User"},
                "body": {
                    "text": "",
                    "attachments": [{"type": "location"}],
                },
                "recipient": {"chat_type": "dialog"},
            },
        }
        result = format_message(update)
        assert "📍" in result

    def test_contact_attachment(self):
        update = {
            "update_type": "message_created",
            "message": {
                "sender": {"name": "User"},
                "body": {
                    "text": "",
                    "attachments": [{"type": "contact"}],
                },
                "recipient": {"chat_type": "dialog"},
            },
        }
        result = format_message(update)
        assert "👤" in result

    def test_unknown_attachment_type(self):
        update = {
            "update_type": "message_created",
            "message": {
                "sender": {"name": "User"},
                "body": {
                    "text": "",
                    "attachments": [{"type": "something_new"}],
                },
                "recipient": {"chat_type": "dialog"},
            },
        }
        result = format_message(update)
        assert "📦" in result
        assert "something_new" in result
