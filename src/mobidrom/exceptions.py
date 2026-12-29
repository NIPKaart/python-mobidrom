"""Exceptions for MOBIDROM."""


class MOBIDROMError(Exception):
    """Generic MOBIDROM exception."""


class MOBIDROMConnectionError(MOBIDROMError):
    """MOBIDROM connection exception."""
