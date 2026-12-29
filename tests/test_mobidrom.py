"""Basic tests for MOBIDROM."""

from unittest.mock import patch

import pytest
from aiohttp import ClientError, ClientSession
from aresponses import ResponsesMockServer

from mobidrom import MOBIDROM, MOBIDROMConnectionError
from mobidrom.const import API_HOST


async def test_json_request(aresponses: ResponsesMockServer) -> None:
    """Test JSON response is handled correctly."""
    aresponses.add(
        API_HOST,
        "/api/test",
        "GET",
        aresponses.Response(
            status=200,
            headers={"Content-Type": "application/json"},
            text='{"status": "ok"}',
        ),
    )

    async with MOBIDROM() as client:
        response = await client._request("test")

    assert response == {"status": "ok"}


@pytest.mark.parametrize("error", [ClientError, TimeoutError])
async def test_connection_error(error: type[Exception]) -> None:
    """Wrap request failures without closing the caller's session."""
    async with ClientSession() as session:
        async with MOBIDROM(session=session) as client:
            with (
                patch.object(session, "request", side_effect=error),
                pytest.raises(MOBIDROMConnectionError),
            ):
                await client._request("test")
        assert not session.closed
