"""Asynchronous Python client for MOBIDROM."""

from __future__ import annotations

import asyncio
import socket
from dataclasses import dataclass
from importlib import metadata
from typing import Any, Self

from aiohttp import ClientError, ClientSession
from aiohttp.hdrs import METH_GET
from yarl import URL

from .const import API_HOST, API_PATH
from .exceptions import MOBIDROMConnectionError

VERSION: str = metadata.version(__package__)  # ty:ignore[invalid-argument-type]


@dataclass
class MOBIDROM:
    """Main class for handling connections with the MOBIDROM API."""

    request_timeout: float = 10.0
    session: ClientSession | None = None

    _close_session: bool = False
    _base_url = URL.build(scheme="https", host=API_HOST, path=API_PATH)

    async def _request(
        self,
        uri: str,
        *,
        method: str = METH_GET,
        params: dict[str, Any] | None = None,
    ) -> Any:
        """Handle a request to the MOBIDROM API."""
        url = self._base_url.join(URL(uri))

        headers = {
            "Accept": "application/json",
            "User-Agent": f"PythonMOBIDROM/{VERSION}",
        }

        if self.session is None:
            self.session = ClientSession()
            self._close_session = True

        try:
            async with asyncio.timeout(self.request_timeout):
                response = await self.session.request(
                    method,
                    url,
                    params=params,
                    headers=headers,
                )
                response.raise_for_status()
        except TimeoutError as exception:
            msg = "Timeout occurred while connecting to the API."
            raise MOBIDROMConnectionError(msg) from exception
        except (ClientError, socket.gaierror) as exception:
            msg = "Error occurred while communicating with the API."
            raise MOBIDROMConnectionError(msg) from exception

        return await response.json()

    async def close(self) -> None:
        """Close open client session."""
        if self.session and self._close_session:
            await self.session.close()

    async def __aenter__(self) -> Self:
        """Async enter."""
        return self

    async def __aexit__(self, *_exc_info: object) -> None:
        """Async exit."""
        await self.close()
