import logging
from typing import Any

import aiohttp

logger = logging.getLogger(__name__)

MAX_API_BASE_URL = "https://botapi.max.ru"


class MaxBotClient:
    """Client for the Max messenger Bot API using long polling."""

    def __init__(self, token: str) -> None:
        self.token = token
        self.base_url = MAX_API_BASE_URL
        self._session: aiohttp.ClientSession | None = None

    async def start(self) -> None:
        self._session = aiohttp.ClientSession()

    async def close(self) -> None:
        if self._session:
            await self._session.close()
            self._session = None

    async def _request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        json_data: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Make a request to the Max Bot API."""
        if not self._session:
            raise RuntimeError("Client session not started. Call start() first.")

        request_params = dict(params) if params else {}
        request_params["access_token"] = self.token

        url = f"{self.base_url}/{path}"
        async with self._session.request(
            method, url, params=request_params, json=json_data
        ) as response:
            response.raise_for_status()
            return await response.json()

    async def get_me(self) -> dict[str, Any]:
        """Get information about the bot."""
        return await self._request("GET", "me")

    async def get_updates(
        self,
        marker: int | None = None,
        limit: int = 100,
        timeout: int = 30,
    ) -> dict[str, Any]:
        """Get updates using long polling."""
        params: dict[str, Any] = {
            "limit": limit,
            "timeout": timeout,
        }
        if marker is not None:
            params["marker"] = marker

        return await self._request("GET", "updates", params=params)

    async def send_message(
        self,
        text: str,
        chat_id: int | None = None,
        user_id: int | None = None,
    ) -> dict[str, Any]:
        """Send a text message."""
        params: dict[str, Any] = {}
        if chat_id is not None:
            params["chat_id"] = chat_id
        if user_id is not None:
            params["user_id"] = user_id

        return await self._request(
            "POST", "messages", params=params, json_data={"text": text}
        )
