"""Parking Light resources as published by the MOBIDROM catalog."""

from enum import StrEnum

API_HOST = "www.mobilitaetsdaten.nrw"
API_PATH = "/api/systemadapter-mobilithek-exporter/"
_BASE = f"https://{API_HOST}{API_PATH}"


class ParkingFeed(StrEnum):
    """Parking Light JSON resources, grouped by product."""

    PARKING_NRW = _BASE + "parken-nrw.json"
    PARKING_APAG = _BASE + "parkplaetze-apag.json"
    PARKING_APCOA = _BASE + "parking-apcoa.json"
    PARKING_BERGKAMEN = _BASE + "parkplaetze-bergkamen.json"
    PARKING_BIELEFELD = _BASE + "parkplaetze-bielefeld.json"
    PARKING_BOTTROP = _BASE + "parking-bottrop.json"
    PARKING_CONTIPARK = _BASE + "parkplaetze-contipark.json"
    PARKING_DORTMUND = _BASE + "parkpltaeze-dortmund.json"
    PARKING_DUESSELDORF = _BASE + "parkplaetze-duesseldorf.json"
    PARKING_GOLDBECK = _BASE + "parkplaetze-goldbeck.json"
    PARKING_HERNE = _BASE + "parkplaetze-herne.json"
    PARKING_KOELN = _BASE + "parkplaetze-koeln.json"
    PARKING_WUPPERTAL = _BASE + "parkplaetze-wuppertal.json"

    PR_NRW = _BASE + "gebndelte-daten-parkride-nrw.json"
    PR_VRR = _BASE + "vrr-pr.json"
    PR_BIELEFELD = _BASE + "pr-bielefeld.json"
    PR_BONN = _BASE + "pr-bonn.json"
    PR_BOTTROP = _BASE + "pr-bottrop.json"
    PR_DORTMUND = _BASE + "pr-dortmund.json"
    PR_HERNE = _BASE + "pr-herne.json"
    PR_KOELN = _BASE + "pr-koeln.json"
    PR_MUENSTER = _BASE + "parkride-muenster.json"
    PR_OBERHAUSEN = _BASE + "pr-oberhausen.json"

    DISABLED_NRW = _BASE + "behindertenparkplaetze-nrw.json"
    DISABLED_BIELEFELD = _BASE + "behindertenparkplaetze-bielefeld.json"
    DISABLED_BOTTROP = _BASE + "behindertenparkplaetze-bottrop.json"
    DISABLED_DORTMUND = _BASE + "behindertenparkplaetze-dortmund.json"
    DISABLED_GELSENKIRCHEN = _BASE + "behindertenparkplaetze-gelsenkirchen.json"
    DISABLED_KOELN = _BASE + "behindertenparkplaetze-koeln.json"
