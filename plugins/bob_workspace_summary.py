"""
Bob Workspace Summary plugin.
"""
from __future__ import annotations

from pathlib import Path

PLUGIN = {
    "name": "bob_workspace_summary",
    "description": "Summarize Bob workspace: action/plugin counts, key files, wallpaper status.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    base = Path(__file__).resolve().parent.parent
    actions = len(list((base / "actions").glob("*.py"))) if (base / "actions").exists() else 0
    plugins = len(list((base / "plugins").glob("*.py"))) if (base / "plugins").exists() else 0
    assets = base / "assets"
    wp = any((assets / f"bob_background{e}").exists() for e in (".png", ".jpg", ".jpeg", ".webp"))
    key = [
        "main.py", "ui.py", "bob/personality.py", "actions/google_home.py",
        "dashboard/server.py", "dashboard/static/world_map.html",
    ]
    present = [k for k in key if (base / k).exists()]
    return (
        "BOB // ECHO-7 WORKSPACE SUMMARY\n"
        f"Base: {base}\n"
        f"Action files: {actions}\n"
        f"Plugin files: {plugins}\n"
        f"Wallpaper: {'ACTIVE' if wp else 'MISSING'}\n"
        f"Key files present: {len(present)}/{len(key)}\n"
        + "\n".join(f"- {k}" for k in present)
    )
