"""
Bob Live Ops plugin - quick overview of live systems.
"""
from __future__ import annotations

from pathlib import Path

PLUGIN = {
    "name": "bob_live_ops",
    "description": "Bob/ECHO-7 live ops overview: map, smart home, diagnostics, wallpaper, camera readiness.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    base = Path(__file__).resolve().parent.parent
    map_ok = (base / "dashboard" / "static" / "world_map.html").exists()
    wp = any((base / "assets" / f"bob_background{e}").exists() for e in (".png", ".jpg", ".jpeg", ".webp"))
    return (
        "BOB // ECHO-7 LIVE OPS\n"
        f"Map: {'READY' if map_ok else 'MISSING'}\n"
        f"Wallpaper: {'ACTIVE' if wp else 'MISSING'}\n"
        "Smart Home: configure Home Assistant/webhook for live control\n"
        "Cameras: open map -> 'ALLA KAMEROR' for Sweden free cameras\n"
        "Diagnostics: run bob_diagnostics for full status"
    )
