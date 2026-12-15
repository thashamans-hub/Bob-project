"""
Bob Quick Health plugin.
"""
from __future__ import annotations

from pathlib import Path

PLUGIN = {
    "name": "bob_quick_health",
    "description": "Quick Bob health/readiness summary.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    base = Path(__file__).resolve().parent.parent
    checks = [
        ("README", (base / "readme.md").exists()),
        ("requirements", (base / "requirements.txt").exists()),
        ("site", (base / "site" / "index.html").exists()),
        ("map", (base / "dashboard" / "static" / "world_map.html").exists()),
        ("actions", (base / "actions").exists()),
        ("plugins", (base / "plugins").exists()),
    ]
    ok = sum(1 for _, v in checks if v)
    lines = [f"BOB // ECHO-7 QUICK HEALTH: {ok}/{len(checks)}"]
    for k, v in checks:
        lines.append(f"- {k}: {'OK' if v else 'MISSING'}")
    return "\n".join(lines)
