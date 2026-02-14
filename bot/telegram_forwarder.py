import logging
from typing import Any

import aiohttp

logger = logging.getLogger(__name__)

TELEGRAM_API_BASE_URL = "https://api.telegram.org"


class TelegramForwarder:
    """Sends messages to a Telegram chat via the Telegram Bot API."""

    def __init__(self, token: str, chat_id: str) -> None:
        self.token = token
        self.chat_id = chat_id
        self.base_url = f"{TELEGRAM_API_BASE_URL}/bot{self.token}"
        self._session: aiohttp.ClientSession | None = None

    async def start(self) -> None:
        self._session = aiohttp.ClientSession()

    async def close(self) -> None:
        if self._session:
            await self._session.close()
            self._session = None

    async def send_message(self, text: str) -> dict[str, Any]:
        """Send a text message to the configured Telegram chat."""
        if not self._session:
            raise RuntimeError("Session not started. Call start() first.")

        url = f"{self.base_url}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": text,
            "parse_mode": "HTML",
        }

        async with self._session.post(url, json=payload) as response:
            response.raise_for_status()
            result = await response.json()
            if not result.get("ok"):
                logger.error("Telegram API error: %s", result)
            return result

    async def send_photo(
        self, photo_url: str, caption: str | None = None
    ) -> dict[str, Any]:
        """Send a photo to the configured Telegram chat."""
        if not self._session:
            raise RuntimeError("Session not started. Call start() first.")

        url = f"{self.base_url}/sendPhoto"
        payload: dict[str, Any] = {
            "chat_id": self.chat_id,
            "photo": photo_url,
        }
        if caption:
            payload["caption"] = caption
            payload["parse_mode"] = "HTML"

        async with self._session.post(url, json=payload) as response:
            response.raise_for_status()
            result = await response.json()
            if not result.get("ok"):
                logger.error("Telegram API error: %s", result)
            return result
