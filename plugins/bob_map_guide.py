"""
Bob Map Guide plugin.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_map_guide",
    "description": "Guide for Bob's live map and Swedish camera features.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return (
        "BOB // ECHO-7 MAP GUIDE\n"
        "- Open map: 'open map' / map_controller action=open\n"
        "- Show all cameras: click 'ALLA KAMEROR' or map_controller action=all\n"
        "- Filters: region, source (Trafikverket/WebcamCollections/Egna), type, search\n"
        "- Free Swedish cameras: Trafikverket/LiveTrafik (all SE) + WebcamCollections + your own HTTPS cameras\n"
        "- Buttons: Refresh, Zoom to matches, Export GeoJSON, Fullscreen, Locate, Home"
    )
