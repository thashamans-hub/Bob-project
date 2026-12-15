"""
Bob Compact Status plugin.
"""
from __future__ import annotations

from datetime import datetime

try:
    import psutil
except Exception:
    psutil = None

PLUGIN = {
    "name": "bob_status_compact",
    "description": "Compact one-screen Bob/ECHO-7 status.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    now = datetime.now().strftime("%H:%M:%S")
    parts = [f"BOB // ECHO-7 {now}"]
    if psutil:
        try:
            parts.append(f"CPU {psutil.cpu_percent(interval=0.1):.0f}%")
            parts.append(f"RAM {psutil.virtual_memory().percent:.0f}%")
            parts.append(f"PROC {len(psutil.pids())}")
        except Exception:
            pass
    parts.append("NOMINAL")
    return " | ".join(parts)
