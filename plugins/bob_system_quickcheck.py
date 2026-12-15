"""
Bob System Quickcheck plugin.
"""
from __future__ import annotations

import platform
import shutil
from pathlib import Path

PLUGIN = {
    "name": "bob_system_quickcheck",
    "description": "Quick local system/workspace readiness check for Bob/ECHO-7.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    base = Path(__file__).resolve().parent.parent
    checks = {
        "python": shutil.which("python") or shutil.which("py") or "missing",
        "platform": platform.platform(),
        "map": (base / "dashboard" / "static" / "world_map.html").exists(),
        "actions_dir": (base / "actions").exists(),
        "plugins_dir": (base / "plugins").exists(),
        "config_dir": (base / "config").exists(),
    }
    lines = ["BOB // ECHO-7 QUICKCHECK"]
    for k, v in checks.items():
        lines.append(f"- {k}: {v}")
    return "\n".join(lines)
