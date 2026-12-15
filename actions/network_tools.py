from __future__ import annotations

import socket
import subprocess
import sys


def network_tools(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "local_ip").strip().lower()
    host = str(params.get("host") or params.get("target") or "").strip()
    count = int(params.get("count") or 4)
    count = max(1, min(count, 10))

    if action in {"local_ip", "ip"}:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            try:
                s.connect(("8.8.8.8", 80))
                ip = s.getsockname()[0]
            finally:
                s.close()
            return ip
        except Exception as e:
            return f"Could not determine local IP: {e}"

    if action in {"hostname"}:
        try:
            return socket.gethostname()
        except Exception as e:
            return f"hostname failed: {e}"

    if action in {"resolve", "dns"}:
        if not host:
            return "Missing host."
        try:
            return socket.gethostbyname(host)
        except Exception as e:
            return f"DNS resolve failed: {e}"

    if action in {"ping"}:
        if not host:
            return "Missing host."
        try:
            if sys.platform == "win32":
                cmd = ["ping", "-n", str(count), host]
            else:
                cmd = ["ping", "-c", str(count), host]
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            out = (p.stdout or p.stderr or "").strip()
            return out[-2000:] if out else f"ping exit code {p.returncode}"
        except Exception as e:
            return f"Ping failed: {e}"

    return "Unknown action. Use: local_ip, hostname, resolve, ping."


TOOL = {
    "name": "network_tools",
    "description": "Network utilities: local IP, hostname, DNS resolve, ping.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "local_ip|hostname|resolve|ping"},
            "host": {"type": "STRING", "description": "Hostname/IP for resolve/ping"},
            "count": {"type": "INTEGER", "description": "Ping count (1-10, default 4)"},
        },
        "required": ["action"],
    },
    "handler": network_tools,
}
