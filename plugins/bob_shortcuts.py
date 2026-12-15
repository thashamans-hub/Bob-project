"""
Bob Shortcuts plugin - quick command cheatsheet for Bob.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_shortcuts",
    "description": "Show quick Bob command shortcuts/cheatsheet. Use when user asks for shortcuts, commands, or what to say.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "category": {"type": "STRING", "description": "all|system|smart_home|tools|ui"},
        },
    },
}


def run(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    cat = str(params.get("category") or "all").strip().lower()
    sections = {
        "system": "SYSTEM: 'Bob status', 'disk usage', 'battery status', 'top cpu processes', 'network info'.",
        "smart_home": "SMART HOME: 'turn on living room light', 'set brightness 40%', 'activate scene', 'run routine', 'google home status'.",
        "tools": "TOOLS: 'convert 10 km to miles', 'base64 encode ...', 'decode jwt ...', 'hash text ...', 'epoch now', 'regex find ...'.",
        "ui": "UI: 'open map', 'reload map', 'set wallpaper', 'show/hide HUD face', 'open content panel'.",
    }
    if cat in sections:
        return f"BOB // SHORTCUTS\n{sections[cat]}"
    return "BOB // SHORTCUTS\n" + "\n".join(sections.values())
