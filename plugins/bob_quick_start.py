"""
Bob Quick Start plugin.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_quick_start",
    "description": "Quick start guide for Bob/ECHO-7.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return (
        "BOB // ECHO-7 QUICK START\n"
        "1. Say 'Hey Jarvis' or use the UI to talk to Bob.\n"
        "2. Ask for diagnostics/status: 'Bob status' / 'run diagnostics'.\n"
        "3. Smart home: configure Home Assistant or webhook, then 'turn on ...'.\n"
        "4. Use tools: convert, hash, encode, regex, json, file preview, map.\n"
        "5. Customize: set wallpaper, toggle BOB VISAGE / ECHO CORE."
    )
