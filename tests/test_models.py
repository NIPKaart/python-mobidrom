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
        {"numberOfSpaces": -1},
        {"availableSpaces": True},
        {"isOpenNow": 0},
        {"lastUpdate": "not-a-date"},
        {"lastUpdate": "2026-12-29T12:00:00"},
        {"assignedFor": [None]},
        {"assignedFor": [{"availableSpaces": False}]},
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
    """Preserve conflicting Bottrop-style rows and exact repeats in order."""
    first = {**SITE, "id": "11", "numberOfSpaces": 45}
    other = {
        **first,
        "numberOfSpaces": 71,
        "locationAndDimension": {
            "coordinatesForDisplay": {"longitude": 6.8, "latitude": 51.3}
        },
    }
    rows = [first, SITE, other, {**SITE, "id": "12"}, other, SITE]
    result = parse({"parkingPublicationLight": {"parkingSite": rows}})
    assert result.received_count == len(rows)
    assert result.duplicate_ids == {"11", SITE["id"]}
    assert [site.raw for site in result.sites] == rows
    assert result.complete is None


def test_malformed_duplicate() -> None:
    """Repeated IDs must not bypass validation."""
    with pytest.raises(MOBIDROMDataError, match="Negative numberOfSpaces"):
        parse(
            {
                "parkingPublicationLight": {
                    "parkingSite": [SITE, {**SITE, "numberOfSpaces": -1}]
                }
            }
        )


@pytest.mark.parametrize("negative", [-21, -31, -102])
def test_negative_assignment_preserves_sites(negative: int) -> None:
    """APCOA customer anomalies must not erase the other source claims."""
    site = {
        **SITE,
        "id": "second",
        "numberOfSpaces": 413,
        "availableSpaces": 12,
        "assignedFor": [
            {"user": "women", "availableSpaces": 0},
            {"user": "disabled", "availableSpaces": 11},
            {"user": "customers", "availableSpaces": negative},
            {"user": "other"},
        ],
    }
    result = parse({"parkingPublicationLight": {"parkingSite": [SITE, site]}})
    assert not result.duplicate_ids
    assert result.received_count == 2
    assert result.complete is None
    first, second = result.sites
    assert first.id == SITE["id"]
    assert second.number_of_spaces == 413
    assert second.available_spaces == 12
    assert second.assigned_for is not None
    assert [a.available_spaces for a in second.assigned_for] == [0, 11, None, None]
    assert [a.invalid_available_spaces for a in second.assigned_for] == [
        None,
        None,
        negative,
        None,
    ]
    assert second.assigned_for[2].raw["availableSpaces"] == negative
    assert second.raw["assignedFor"][2]["availableSpaces"] == negative


def test_assignment_error_location() -> None:
    """Wrong field types still identify the offending site and assignment."""
    site = {**SITE, "id": "example", "assignedFor": [{"availableSpaces": "-21"}]}
    with pytest.raises(
        MOBIDROMDataError, match=r"example.*assignedFor\[0\].*availableSpaces"
    ):
        parse({"parkingPublicationLight": {"parkingSite": [site]}})


def test_negative_site_availability() -> None:
    """A transient negative reading affects only that site's general count."""
    site = {
        **SITE,
        "numberOfSpaces": 588,
        "availableSpaces": -1,
        "assignedFor": [{"user": "shortTermParkers", "availableSpaces": 588}],
    }
    result = parse(
        {
            "parkingPublicationLight": {
                "parkingSite": [site, {**SITE, "id": "next", "availableSpaces": 0}]
            }
        }
    )
    first, second = result.sites
    assert first.number_of_spaces == 588
    assert first.available_spaces is None
    assert first.invalid_available_spaces == first.raw["availableSpaces"] == -1
    assert first.assigned_for is not None
    assert first.assigned_for[0].available_spaces == 588
    assert second.available_spaces == 0
    assert second.invalid_available_spaces is None
