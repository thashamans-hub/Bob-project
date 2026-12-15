"""
Bob Quick Commands plugin.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_quick_commands",
    "description": "Quick Bob/ECHO-7 command cheatsheet for map, smart home, diagnostics, and utilities.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return """BOB // ECHO-7 QUICK COMMANDS
- Map: "open map", "show all cameras", "reload map", "close map"
- Smart Home: "turn on/off <device>", "set brightness", "google_home status"
- Diagnostics: "run bob_diagnostics", "system status", "battery status"
- Files/Text: json_validate/json_minify, csv_to_markdown, line_numbers, url_encode_decode
- Tip: Use 'ALLA KAMEROR' in map to load all free Swedish cameras."""
