"""Offline requests for real Parking Light resource paths."""

import asyncio
import json
from datetime import UTC, datetime
from unittest.mock import Mock, patch

import pytest
from aiohttp import ClientConnectionError, ClientSession
from aresponses import ResponsesMockServer

from mobidrom import (
    MOBIDROM,
    MOBIDROMConnectionError,
    MOBIDROMDataError,
    ParkingFeed,
)

from . import load_fixtures

HOST = "www.mobilitaetsdaten.nrw"
ROOT = "/api/systemadapter-mobilithek-exporter/"


@pytest.mark.parametrize(
    ("feed", "filename", "resource", "count"),
    [
        (ParkingFeed.PARKING_DUESSELDORF, "duesseldorf", "parkplaetze-duesseldorf", 2),
        (ParkingFeed.PR_VRR, "vrr", "vrr-pr", 2),
        (
            ParkingFeed.DISABLED_BIELEFELD,
            "bielefeld",
            "behindertenparkplaetze-bielefeld",
            1,
        ),
    ],
)
async def test_publication(
    aresponses: ResponsesMockServer,
    feed: ParkingFeed,
    filename: str,
    resource: str,
    count: int,
) -> None:
    """Preserve the complete source payload, including unknown fields."""
    body = load_fixtures(f"{filename}.json")
    aresponses.add(
        HOST,
        f"{ROOT}{resource}.json",
        "GET",
        aresponses.Response(
            text=body, headers={"Content-Type": "application/octet-stream"}
        ),
    )
    start = datetime.now(UTC)
    async with MOBIDROM() as client:
        result = await client.parking_collection(feed)
    assert start <= result.fetched_at <= datetime.now(UTC)
    assert result.resource_url == feed
    assert result.raw == json.loads(body)
    assert result.received_count == count
    assert result.complete is None
    assert result.publication_time is not None
    assert [site.raw for site in result.sites] == result.raw["parkingPublicationLight"][
        "parkingSite"
    ]
    first = result.sites[0]
    if feed is ParkingFeed.PARKING_DUESSELDORF:
        assert first.available_spaces == 0
        assert first.number_of_spaces == 660
        assert first.is_open_now is True
        assert first.last_update == datetime.fromisoformat("2026-12-29T11:08:10.823Z")
        assert result.sites[1].id == "66[P+R Benrath S ]"
        assert result.sites[1].available_spaces is None
    elif feed is ParkingFeed.PR_VRR:
        assert first.last_update is None
        assert first.available_spaces == 262
        assert first.assigned_for is not None
        assert first.assigned_for[0].user == "disabled"
        assert first.assigned_for[0].available_spaces is None
        assert first.assigned_for[-1].user == "familys"
    else:
        assert first.number_of_spaces == 2
        assert first.location_descriptor == "Jöllenbeck"
        assert (first.longitude, first.latitude) == (8.528467, 52.086584)


async def test_retry_gateway(aresponses: ResponsesMockServer) -> None:
    """Retry a transient gateway error once and honor a custom catalog filename."""
    path = ROOT + "another.json"
    aresponses.add(HOST, path, "GET", aresponses.Response(status=503))
    aresponses.add(HOST, path, "GET", load_fixtures("vrr.json"))
    async with MOBIDROM() as client:
        result = await client.parking_collection(f"https://{HOST}{path}")
    assert result.received_count == 2


@pytest.mark.parametrize("status", [206, 302, 404, 429])
async def test_http_failure(aresponses: ResponsesMockServer, status: int) -> None:
    """Reject partial responses, redirects and non-retryable errors."""
    aresponses.add(
        HOST, ROOT + "vrr-pr.json", "GET", aresponses.Response(status=status)
    )
    async with MOBIDROM() as client:
        with pytest.raises(MOBIDROMConnectionError, match=str(status)):
            await client.parking_collection(ParkingFeed.PR_VRR)


async def test_invalid_json(aresponses: ResponsesMockServer) -> None:
    """A truncated JSON body cannot produce a collection."""
    aresponses.add(HOST, ROOT + "vrr-pr.json", "GET", '{"parkingPublicationLight":')
    async with MOBIDROM() as client:
        with pytest.raises(MOBIDROMDataError, match="JSON"):
            await client.parking_collection(ParkingFeed.PR_VRR)


@pytest.mark.parametrize("error", [ClientConnectionError, TimeoutError])
async def test_retry_limit(error: type[Exception]) -> None:
    """Bound retries and leave the caller's session open."""
    async with ClientSession() as session:
        async with MOBIDROM(session=session) as client:
            with (
                patch.object(session, "_request", side_effect=error) as request,
                patch("mobidrom.mobidrom.asyncio.sleep"),
                pytest.raises(MOBIDROMConnectionError),
            ):
                await client.parking_collection(ParkingFeed.PR_VRR)
            assert request.call_count == 2
        assert not session.closed


async def test_read_timeout() -> None:
    """Include the response body in the per-attempt timeout."""

    async def slow_read() -> bytes:
        await asyncio.sleep(2)
        return b""

    async with (
        ClientSession() as session,
        MOBIDROM(session=session, request_timeout=0.01) as client,
    ):
        with patch.object(session, "get") as get:
            response = get.return_value.__aenter__.return_value
            response.status = 200
            response.raise_for_status = Mock()
            with (
                patch.object(response, "read", side_effect=slow_read),
                pytest.raises(MOBIDROMConnectionError) as exc,
            ):
                await client.parking_collection(ParkingFeed.PR_VRR)
            assert isinstance(exc.value.__cause__, TimeoutError)
            assert get.call_count == 2


async def test_invalid_parameters() -> None:
    """Only request resources on the designated service."""
    with pytest.raises(ValueError, match="request_timeout"):
        MOBIDROM(request_timeout=0)
    async with MOBIDROM() as client:
        with pytest.raises(ValueError, match="resource URL"):
            await client.parking_collection("https://example.org/feed.json")


@pytest.mark.parametrize(
    ("feed", "filename"),
    [
        (ParkingFeed.PARKING_DORTMUND, "parkpltaeze-dortmund.json"),
        (ParkingFeed.PARKING_NRW, "parken-nrw.json"),
        (ParkingFeed.PARKING_APCOA, "parking-apcoa.json"),
        (ParkingFeed.PARKING_BOTTROP, "parking-bottrop.json"),
        (ParkingFeed.PR_MUENSTER, "parkride-muenster.json"),
        (ParkingFeed.PR_NRW, "gebndelte-daten-parkride-nrw.json"),
        (ParkingFeed.DISABLED_NRW, "behindertenparkplaetze-nrw.json"),
    ],
)
async def test_catalog_filenames(
    aresponses: ResponsesMockServer, feed: ParkingFeed, filename: str
) -> None:
    """Keep the original file spelling, including the Dortmund typo."""
    aresponses.add(HOST, ROOT + filename, "GET", load_fixtures("duesseldorf.json"))
    async with MOBIDROM() as client:
        publication = await client.parking_collection(feed)
    assert publication.resource_url == f"https://{HOST}{ROOT}{filename}"
