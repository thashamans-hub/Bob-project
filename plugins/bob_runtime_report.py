"""
Bob Runtime Report plugin.
"""
from __future__ import annotations

import os
import platform
import sys
from datetime import datetime

try:
    import psutil
except Exception:
    psutil = None

PLUGIN = {
    "name": "bob_runtime_report",
    "description": "Bob/ECHO-7 runtime report: Python, OS, cwd, uptime, process count.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    lines = ["BOB // ECHO-7 RUNTIME REPORT"]
    lines.append(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"OS: {platform.system()} {platform.release()}")
    lines.append(f"Python: {sys.version.split()[0]}")
    lines.append(f"CWD: {os.getcwd()}")
    if psutil:
        try:
            boot = datetime.fromtimestamp(psutil.boot_time())
            up = datetime.now() - boot
            lines.append(f"System uptime: {str(up).split('.')[0]}")
            lines.append(f"Processes: {len(psutil.pids())}")
        except Exception:
            pass
    lines.append("State: NOMINAL")
    return "\n".join(lines)
