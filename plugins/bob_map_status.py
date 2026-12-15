"""Bob Map Status plugin."""
from __future__ import annotations

from pathlib import Path

PLUGIN = {
    "name": "bob_map_status",
    "description": "Report Bob/ECHO-7 map readiness, Sweden camera catalogue and controls.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    base = Path(__file__).resolve().parent.parent
    map_file = base / "dashboard" / "static" / "world_map.html"
    catalog_js = base / "dashboard" / "static" / "sweden_cameras.js"
    source = base / "sweden_cameras.json"
    has_map = map_file.is_file()
    text = map_file.read_text(encoding="utf-8", errors="ignore") if has_map else ""

    counts = "0 svenska / 0 poster"
    try:
        import json

        data = json.loads(source.read_text(encoding="utf-8-sig"))
        all_rows = data.get("sweden_camera_locations", [])
        counts = f"{sum(1 for row in all_rows if row.get('country', 'SE') == 'SE')} svenska / {len(all_rows)} poster"
    except Exception as exc:
        counts = f"kunde inte läsas ({exc})"

    checks = {
        "ALLA KAMEROR button": "allCameras" in text,
        "SVERIGES KAMEROR button": "swedenCameras" in text,
        "Sweden catalogue script": "sweden_cameras.js" in text and catalog_js.is_file(),
        "Sweden map layer": 'data-filter="sweden"' in text,
        "Trafikverket source": "trafikverket" in text.lower(),
        "WebcamCollections source": "webcamcollections" in text.lower(),
        "Custom cameras": "addCamera" in text,
        "GeoJSON export": "exportCameras" in text,
        "QA hook": "window.bobMapStats" in text,
        "Map proxy hosts": "api.livetrafik.com" in text,
    }
    lines = ["BOB // ECHO-7 MAP STATUS"]
    lines.append(f"Map file: {'READY' if has_map else 'MISSING'}")
    lines.append(f"Sweden catalogue: {counts}")
    for key, value in checks.items():
        lines.append(f"- {key}: {'OK' if value else 'MISSING'}")
    lines.append("Tip: 'Show all cameras' or 'Show Sweden cameras' to load every free source.")
    return "\n".join(lines)
