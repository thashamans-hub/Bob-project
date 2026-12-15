"""
Bob Map Power plugin.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_map_power",
    "description": "Power tips for Bob's live map and all Sweden free cameras.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return """BOB // ECHO-7 MAP POWER
- 'ALLA KAMEROR': loads/resets to all Sweden free cameras.
- 'RENSA FILTER': clears filters quickly.
- Filter by region/source/type/search, then 'ZOOMA PÅ MATCHNINGAR'.
- 'EXPORTERA GEOJSON' exports current filtered cameras.
- Add custom HTTPS camera by clicking map + name + URL.
- Use map_controller action=all/open/reload/status for voice/automation."""