"""
Bob Launcher Hints plugin - quick hints for common Bob commands.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_launcher_hints",
    "description": "Give quick Bob/ECHO-7 launcher hints for common tasks.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return (
        "BOB // ECHO-7 LAUNCHER HINTS\n"
        "- 'Open map' / 'reload map'\n"
        "- 'Smart home status' / 'turn on ...'\n"
        "- 'Run diagnostics' / 'system snapshot'\n"
        "- 'Set wallpaper <path>' / 'wallpaper status'\n"
        "- 'Convert/hash/encode/regex ...' for tool actions"
    )
