"""Exceptions for MOBIDROM."""


class MOBIDROMError(Exception):
    """Generic MOBIDROM exception."""


class MOBIDROMConnectionError(MOBIDROMError):
    """MOBIDROM connection exception."""


class MOBIDROMDataError(MOBIDROMError):
    """The response cannot be read as a valid Parking Light publication."""
