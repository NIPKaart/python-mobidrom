"""Asynchronous Python client for MOBIDROM."""

from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass, field
from datetime import UTC, datetime
from importlib import metadata
from math import isfinite
from typing import Self

from aiohttp import (
    ClientConnectionError,
    ClientError,
    ClientResponseError,
    ClientSession,
)
from yarl import URL

from .const import API_HOST, API_PATH
from .exceptions import MOBIDROMConnectionError, MOBIDROMDataError
from .models import ParkingPublication

VERSION = metadata.version("mobidrom")


def _resource(value: str) -> URL:
    url = URL(str(value))
    if (
        url.scheme != "https"
        or url.host != API_HOST
        or url.port != 443
        or url.user is not None
        or not url.path.startswith(API_PATH)
        or not url.path.endswith(".json")
        or url.fragment
    ):
        msg = "Expected a MOBIDROM Parking Light JSON resource URL"
        raise ValueError(msg)
    return url


@dataclass
class MOBIDROM:
    """Fetch one Parking Light distribution per call."""

    request_timeout: float = 10.0
    session: ClientSession | None = None
    _close_session: bool = field(default=False, init=False)

    def __post_init__(self) -> None:
        """Require a finite, positive timeout per attempt."""
        if not isfinite(self.request_timeout) or self.request_timeout <= 0:
            msg = "request_timeout must be positive and finite"
            raise ValueError(msg)

    async def parking_collection(self, resource_url: str) -> ParkingPublication:
        """Fetch the exact catalog resource, retrying transient failures once."""
        url = _resource(resource_url)
        try:
            body = await self._download(url)
        except (ClientError, TimeoutError) as err:
            msg = f"Could not retrieve {url}: {err}"
            raise MOBIDROMConnectionError(msg) from err

        fetched_at = datetime.now(UTC)
        try:
            data = json.loads(body)
        except ValueError as err:
            msg = f"Invalid JSON from {url}"
            raise MOBIDROMDataError(msg) from err
        return ParkingPublication.from_dict(
            data, resource_url=str(url), fetched_at=fetched_at
        )

    async def _download(self, url: URL) -> bytes:
        """Retry only transient transport and gateway failures."""
        try:
            return await self._request(url)
        except ClientResponseError as err:
            if err.status not in {502, 503, 504}:
                raise
        except (ClientConnectionError, TimeoutError):
            pass
        await asyncio.sleep(0.5)
        return await self._request(url)

    async def _request(self, url: URL) -> bytes:
        """Read the entire body within the deadline, including octet-stream JSON."""
        if self.session is None:
            self.session = ClientSession()
            self._close_session = True
        headers = {
            "Accept": "application/json, application/octet-stream",
            "User-Agent": f"PythonMOBIDROM/{VERSION}",
        }
        async with asyncio.timeout(self.request_timeout):
            async with self.session.get(
                url, headers=headers, allow_redirects=False
            ) as response:
                response.raise_for_status()
                if response.status != 200:
                    msg = f"Expected HTTP 200 from {url}, got {response.status}"
                    raise MOBIDROMConnectionError(msg)
                return await response.read()

    async def close(self) -> None:
        """Release only sessions created by the client."""
        if self.session and self._close_session:
            await self.session.close()
            self.session = None

    async def __aenter__(self) -> Self:
        """Async enter."""
        return self

    async def __aexit__(self, *_exc_info: object) -> None:
        """Async exit."""
        await self.close()
