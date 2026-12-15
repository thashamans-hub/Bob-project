"""Bob Camera Commands plugin."""
from __future__ import annotations

PLUGIN = {
    "name": "bob_camera_commands",
    "description": "Show Bob/ECHO-7 map, camera and free-camera commands.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return (
        "BOB // ECHO-7 CAMERA COMMANDS\n"
        "- 'Open map' / 'Close map' / 'Reload map' / 'Map status'\n"
        "- 'Show all cameras' (ALLA KAMEROR)\n"
        "- 'Show Sweden cameras' (SVERIGES KAMEROR)\n"
        "- 'Zoom to matches' / 'Export cameras GeoJSON'\n"
        "- Filter by region/source/type/search in the map panel\n"
        "- Add custom HTTPS camera with name + URL\n"
        "- 'Detect cameras' lists every local webcam by index\n"
        "- 'Start camera 0' / 'Stop camera' / 'Camera snapshot'\n"
        "- 'Camera filter grayscale|high_contrast|sepia|edge|enhance|none'\n"
        "- Filters also apply to the live HUD feed, not just the map"
    )
