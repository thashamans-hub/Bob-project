"""
Bob Capabilities plugin.
Returns a Bob-flavored overview of what Bob can help with.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_capabilities",
    "description": (
        "List Bob's key capabilities and example commands in a Bob/ECHO-7 style. "
        "Use when user asks what Bob can do, capabilities, or help overview."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "format": {
                "type": "STRING",
                "description": "short or full",
            }
        },
    },
}


def run(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    fmt = str(params.get("format") or "short").strip().lower()
    short = (
        "BOB // ECHO-7 CAPABILITIES\n"
        "- Smart home: Google Home/Home Assistant bridge (status, on/off, brightness, scenes, routines)\n"
        "- System: diagnostics, battery, disk, processes, env, network, monitor\n"
        "- Tools: calculator, converters, base64/jwt/epoch/hash, text/json/markdown/color/url\n"
        "- Files/media: notes, clipboard, zip inspect, file hash, media/youtube/video actions\n"
        "- UI: wallpaper command deck, BOB VISAGE/ECHO CORE, live map/content panel"
    )
    if fmt == "full":
        return short + (
            "\n\nExamples: 'Bob, status', 'turn on living room light', 'convert 10 km to miles', "
            "'decode this JWT', 'show disk usage', 'set wallpaper', 'open the map'."
        )
    return short
