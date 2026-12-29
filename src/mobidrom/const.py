"""Parking Light resources as published by the MOBIDROM catalog."""

from enum import StrEnum

API_HOST = "www.mobilitaetsdaten.nrw"
API_PATH = "/api/systemadapter-mobilithek-exporter/"
_BASE = f"https://{API_HOST}{API_PATH}"


class ParkingFeed(StrEnum):
    """Convenience URLs for the three reference distributions."""

    DUESSELDORF = _BASE + "parkplaetze-duesseldorf.json"
    VRR = _BASE + "vrr-pr.json"
    BIELEFELD = _BASE + "behindertenparkplaetze-bielefeld.json"
