"""
Bob Uptime plugin.
"""
from __future__ import annotations

from datetime import datetime

try:
    import psutil
except Exception:
    psutil = None

PLUGIN = {
    "name": "bob_uptime",
    "description": "Show Bob/ECHO-7 host uptime and boot time.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    if psutil is None:
        return "psutil unavailable."
    try:
        boot = datetime.fromtimestamp(psutil.boot_time())
        up = datetime.now() - boot
        return f"BOB // ECHO-7 UPTIME\nBoot: {boot.strftime('%Y-%m-%d %H:%M:%S')}\nUptime: {str(up).split('.')[0]}"
    except Exception as e:
        return f"Uptime error: {e}"
