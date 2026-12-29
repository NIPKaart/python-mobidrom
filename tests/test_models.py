"""Parking Light data quality and timestamp boundaries."""

from datetime import UTC, datetime

import pytest

from mobidrom import MOBIDROMDataError, ParkingPublication

FETCHED = datetime(2026, 12, 29, 12, tzinfo=UTC)
SITE = {
    "id": "1[Example ]",
    "type": "futureType",
    "locationAndDimension": {
        "coordinatesForDisplay": {"longitude": 6.7, "latitude": 51.2},
        "specificAccessInformation": ["Entrance B"],
    },
}


def parse(data: dict) -> ParkingPublication:
    """Replay a saved publication without using the system clock."""
    return ParkingPublication.from_dict(
        data, resource_url="fixture", fetched_at=FETCHED
    )


def test_times_and_raw_values() -> None:
    """Keep opening, special assignments and counts independent."""
    site = {
        **SITE,
        "isOpenNow": False,
        "freeParking": False,
        "temporaryClosed": True,
        "openingTimesDescription": ["MO 08:00-16:00"],
        "assignedFor": [
            {
                "typeOfAssignment": "allowedFor",
                "user": "disabled",
                "availableSpaces": 2,
                "extra": 42,
            }
        ],
        "numberOfSpaces": 0,
        "availableSpaces": 0,
        "lastUpdate": "2026-12-29T12:30:00+01:00",
    }
    stamp = "2026-12-29T11:58:00.123456789Z"
    result = parse(
        {"parkingPublicationLight": {"publicationTime": stamp, "parkingSite": [site]}}
    )
    record = result.sites[0]
    assert record.last_update == datetime(2026, 12, 29, 11, 30, tzinfo=UTC)
    assert result.publication_time == datetime(
        2026, 12, 29, 11, 58, 0, 123456, tzinfo=UTC
    )
    assert result.raw["parkingPublicationLight"]["publicationTime"] == stamp
    assert result.fetched_at == FETCHED
    assert record.type == "futureType"
    assert record.specific_access_information == ("Entrance B",)
    assert record.opening_times_description == ("MO 08:00-16:00",)
    assert record.is_open_now is False
    assert record.free_parking is False
    assert record.temporary_closed is True
    assert record.number_of_spaces == record.available_spaces == 0
    assert record.assigned_for is not None
    assert record.assigned_for[0].available_spaces == 2
    assert record.assigned_for[0].raw["extra"] == 42


def test_unknown_values() -> None:
    """Preserve distinct IDs and distinguish missing lists from empty ones."""
    rows = [SITE, {**SITE, "id": "1[Example]", "assignedFor": []}]
    result = parse({"parkingPublicationLight": {"parkingSite": rows}})
    first, second = result.sites
    assert first.id != second.id
    assert result.publication_time is first.last_update is None
    assert first.name is first.assigned_for is first.is_open_now is None
    assert first.number_of_spaces is first.available_spaces is None
    assert second.assigned_for == ()


@pytest.mark.parametrize(
    "data",
    [
        None,
        {},
        {"parkingPublicationLight": {}},
        {"parkingPublicationLight": {"parkingSite": []}},
        {"parkingPublicationLight": {"parkingSite": [None]}},
    ],
)
def test_bad_publication(data: dict) -> None:
    """An empty response never implies an empty inventory."""
    with pytest.raises(MOBIDROMDataError):
        parse(data)


def test_invalid_retrieval_time() -> None:
    """The retrieval clock must have a timezone."""
    with pytest.raises(MOBIDROMDataError, match="fetched_at"):
        ParkingPublication.from_dict(
            {}, resource_url="fixture", fetched_at=FETCHED.replace(tzinfo=None)
        )


@pytest.mark.parametrize(
    "change",
    [
        {"id": "   "},
        {"id": 1},
        {"type": None},
        {"numberOfSpaces": False},
        {"availableSpaces": -1},
        {"isOpenNow": 0},
        {"lastUpdate": "not-a-date"},
        {"lastUpdate": "2026-12-29T12:00:00"},
        {"assignedFor": [None]},
        {"assignedFor": [{"availableSpaces": -2}]},
        {"openingTimesDescription": [1]},
        {"locationAndDimension": None},
        *[
            {
                "locationAndDimension": {
                    "coordinatesForDisplay": {"latitude": lat, "longitude": lon}
                }
            }
            for lat, lon in [(91, 6), (52, -181), (False, 6), (52, float("nan"))]
        ],
    ],
)
def test_invalid_second_site(change: dict) -> None:
    """A bad row invalidates the response, even after valid records."""
    with pytest.raises(MOBIDROMDataError, match=r"parkingSite\[1\]"):
        parse(
            {
                "parkingPublicationLight": {
                    "parkingSite": [SITE, {**SITE, "id": "2", **change}]
                }
            }
        )


def test_duplicate_ids() -> None:
    """Do not silently pick one location for a shared identifier."""
    with pytest.raises(MOBIDROMDataError, match="Duplicate"):
        parse(
            {
                "parkingPublicationLight": {
                    "parkingSite": [SITE, {**SITE, "name": "Other"}]
                }
            }
        )


def test_assignment_error_location() -> None:
    """Distinguish a negative allocation from general availability."""
    site = {
        **SITE,
        "id": "parking-apcoa-5720",
        "assignedFor": [{"user": "customers", "availableSpaces": -21}],
    }
    with pytest.raises(
        MOBIDROMDataError,
        match=r"parking-apcoa-5720.*assignedFor\[0\].*availableSpaces",
    ):
        parse({"parkingPublicationLight": {"parkingSite": [site]}})
