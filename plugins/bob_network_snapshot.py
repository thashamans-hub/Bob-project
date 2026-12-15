"""
Bob Network Snapshot plugin.
"""
from __future__ import annotations

import socket

PLUGIN = {
    "name": "bob_network_snapshot",
    "description": "Quick Bob/ECHO-7 network snapshot: hostname, local IP, fqdn.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    lines = ["BOB // ECHO-7 NETWORK SNAPSHOT"]
    try:
        host = socket.gethostname()
        lines.append(f"Hostname: {host}")
        try:
            ip = socket.gethostbyname(host)
            lines.append(f"Local IP: {ip}")
        except Exception:
            pass
        try:
            lines.append(f"FQDN: {socket.getfqdn()}")
        except Exception:
            pass
        lines.append("State: NOMINAL")
    except Exception as e:
        lines.append(f"Error: {e}")
    return "\n".join(lines)
