"""
Bob System Snapshot plugin - compact system snapshot in Bob style.
"""
from __future__ import annotations

import platform
import os

try:
    import psutil
except Exception:
    psutil = None

PLUGIN = {
    "name": "bob_system_snapshot",
    "description": "Get a compact Bob/ECHO-7 system snapshot (OS, CPU, RAM, disk, user).",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    lines = ["BOB // ECHO-7 SYSTEM SNAPSHOT"]
    lines.append(f"OS: {platform.system()} {platform.release()}")
    lines.append(f"User: {os.getenv('USERNAME') or os.getenv('USER') or 'unknown'}")
    if psutil:
        try:
            lines.append(f"CPU: {psutil.cpu_percent(interval=0.1):.1f}%")
            vm = psutil.virtual_memory()
            lines.append(f"RAM: {vm.percent:.1f}%")
            du = psutil.disk_usage('C:\\')
            lines.append(f"Disk C:\\: {du.percent:.1f}%")
        except Exception:
            pass
    lines.append("State: READY")
    return "\n".join(lines)
