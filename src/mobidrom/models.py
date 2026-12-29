"""Parking Light records without application-specific selection or inference."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from .exceptions import MOBIDROMDataError


def _optional[T](data: dict, key: str, kind: type[T]) -> T | None:
    value = data.get(key)
    if value is not None and type(value) is not kind:
        msg = f"Invalid {key}"
        raise MOBIDROMDataError(msg)
    return value


def _availability(data: dict) -> tuple[int | None, int | None]:
    """Separate usable counts from negative source values at either level."""
    value = _optional(data, "availableSpaces", int)
    if value is not None and value < 0:
        return None, value
    return value, None


def _time(data: dict, key: str) -> datetime | None:
    value = _optional(data, key, str)
    if value is None:
        return None
    try:
        stamp = datetime.fromisoformat(value)
    except ValueError as err:
        msg = f"Invalid {key}"
        raise MOBIDROMDataError(msg) from err
    if stamp.tzinfo is None:
        msg = f"Missing timezone for {key}"
        raise MOBIDROMDataError(msg)
    return stamp


def _coordinate(point: dict, key: str, limit: int) -> float:
    value = point.get(key)
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not -limit <= value <= limit
    ):
        msg = f"Invalid {key}"
        raise MOBIDROMDataError(msg)
    return value


def _strings(data: dict, key: str) -> tuple[str, ...] | None:
    items = _optional(data, key, list)
    if items is None:
        return None
    if not all(isinstance(item, str) for item in items):
        msg = f"Invalid {key} entry"
        raise MOBIDROMDataError(msg)
    return tuple(items)


@dataclass(frozen=True, slots=True)
class Assignment:
    """An allocation reported by the provider, with no implied measurement time."""

    type_of_assignment: str | None
    user: str | None
    available_spaces: int | None
    vehicle_type: str | None
    fuel_type: str | None
    raw: dict[str, Any] = field(repr=False)
    invalid_available_spaces: int | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Assignment:
        """Keep unknown user categories and attributes intact."""
        if not isinstance(data, dict):
            msg = "Invalid assignedFor entry"
            raise MOBIDROMDataError(msg)
        available, invalid = _availability(data)
        return cls(
            type_of_assignment=_optional(data, "typeOfAssignment", str),
            user=_optional(data, "user", str),
            available_spaces=available,
            invalid_available_spaces=invalid,
            vehicle_type=_optional(data, "vehicleType", str),
            fuel_type=_optional(data, "fuelType", str),
            raw=data,
        )


def _assignments(data: dict) -> tuple[Assignment, ...] | None:
    items = _optional(data, "assignedFor", list)
    if items is None:
        return None
    assignments = []
    for index, item in enumerate(items):
        try:
            assignments.append(Assignment.from_dict(item))
        except MOBIDROMDataError as err:
            msg = f"assignedFor[{index}]: {err}"
            raise MOBIDROMDataError(msg) from err
    return tuple(assignments)


@dataclass(frozen=True, slots=True)
class ParkingSite:
    """One source site with a display point and optional availability."""

    id: str
    type: str
    name: str | None
    description: str | None
    latitude: float
    longitude: float
    location_descriptor: str | None
    specific_access_information: tuple[str, ...] | None
    opening_times_description: tuple[str, ...] | None
    is_open_now: bool | None
    temporary_closed: bool | None
    free_parking: bool | None
    number_of_spaces: int | None
    available_spaces: int | None
    last_update: datetime | None
    assigned_for: tuple[Assignment, ...] | None
    raw: dict[str, Any] = field(repr=False)
    invalid_available_spaces: int | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ParkingSite:
        """Decode one site without trimming or converting its identifier."""
        if not isinstance(data, dict):
            msg = "Invalid parkingSite entry"
            raise MOBIDROMDataError(msg)
        identity = _optional(data, "id", str)
        kind = _optional(data, "type", str)
        if not identity or not identity.strip() or not kind or not kind.strip():
            msg = "Missing parkingSite id or type"
            raise MOBIDROMDataError(msg)
        capacity = _optional(data, "numberOfSpaces", int)
        if capacity is not None and capacity < 0:
            msg = "Negative numberOfSpaces"
            raise MOBIDROMDataError(msg)
        available, invalid = _availability(data)
        location = _optional(data, "locationAndDimension", dict) or {}
        point = _optional(location, "coordinatesForDisplay", dict) or {}
        return cls(
            id=identity,
            type=kind,
            name=_optional(data, "name", str),
            description=_optional(data, "description", str),
            latitude=_coordinate(point, "latitude", 90),
            longitude=_coordinate(point, "longitude", 180),
            location_descriptor=_optional(location, "locationDescriptor", str),
            specific_access_information=_strings(location, "specificAccessInformation"),
            opening_times_description=_strings(data, "openingTimesDescription"),
            is_open_now=_optional(data, "isOpenNow", bool),
            temporary_closed=_optional(data, "temporaryClosed", bool),
            free_parking=_optional(data, "freeParking", bool),
            number_of_spaces=capacity,
            available_spaces=available,
            invalid_available_spaces=invalid,
            last_update=_time(data, "lastUpdate"),
            assigned_for=_assignments(data),
            raw=data,
        )


@dataclass(frozen=True, slots=True)
class ParkingPublication:
    """One successful retrieval. A row count alone cannot establish completeness."""

    resource_url: str
    fetched_at: datetime
    publication_time: datetime | None
    sites: tuple[ParkingSite, ...]
    raw: dict[str, Any] = field(repr=False)
    complete: bool | None = field(default=None, init=False)

    @property
    def received_count(self) -> int:
        """Return the number of source rows received in this response."""
        return len(self.sites)

    @property
    def duplicate_ids(self) -> frozenset[str]:
        """Return source IDs shared by multiple rows in this publication."""
        counts = Counter(site.id for site in self.sites)
        return frozenset(key for key, count in counts.items() if count > 1)

    @classmethod
    def from_dict(
        cls, data: dict[str, Any], *, resource_url: str, fetched_at: datetime
    ) -> ParkingPublication:
        """Validate every row and preserve repeated IDs in source order."""
        if fetched_at.utcoffset() is None:
            msg = "Missing timezone for fetched_at"
            raise MOBIDROMDataError(msg)
        if not isinstance(data, dict):
            msg = "Expected a JSON object"
            raise MOBIDROMDataError(msg)
        publication = _optional(data, "parkingPublicationLight", dict) or {}
        rows = _optional(publication, "parkingSite", list)
        if not rows:
            msg = "Missing or empty parkingSite list"
            raise MOBIDROMDataError(msg)
        sites = []
        for index, row in enumerate(rows):
            try:
                site = ParkingSite.from_dict(row)
            except MOBIDROMDataError as err:
                identity = row.get("id") if isinstance(row, dict) else None
                msg = f"parkingSite[{index}] (id={identity!r}): {err}"
                raise MOBIDROMDataError(msg) from err
            sites.append(site)
        return cls(
            resource_url,
            fetched_at,
            _time(publication, "publicationTime"),
            tuple(sites),
            data,
        )
