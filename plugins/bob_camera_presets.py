"""
Bob Camera Presets plugin.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_camera_presets",
    "description": "Preset guidance for Bob live map camera views across Sweden.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return """BOB // ECHO-7 CAMERA PRESETS
- ALLA SVERIGE: använd 'ALLA KAMEROR' eller action map_open_sweden.
- STOCKHOLM: sök 'Stockholm' i kartsök + ZOOMA PÅ MATCHNINGAR.
- GÖTEBORG: sök 'Göteborg' eller 'E6'.
- MALMÖ: sök 'Malmö' eller 'E20'.
- VÄGAR: filter Källa=Trafikverket, Typ=vägkamera.
- PUBLIKA: filter Källa=WebcamCollections.
- EXPORT: använd 'EXPORTERA GEOJSON' efter filter."""
