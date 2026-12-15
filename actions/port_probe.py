from __future__ import annotations

import socket


def port_probe(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    host = str(params.get("host") or "127.0.0.1").strip()
    port = int(params.get("port") or 0)
    timeout = float(params.get("timeout") or 2.0)
    timeout = max(0.2, min(timeout, 10.0))
    if not port or port < 1 or port > 65535:
        return "Missing/invalid port (1-65535)."
    try:
        with socket.create_connection((host, port), timeout=timeout) as s:
            s.close()
        return f"OPEN: {host}:{port}"
    except Exception as e:
        return f"CLOSED/UNREACHABLE: {host}:{port} ({e})"


TOOL = {
    "name": "port_probe",
    "description": "Check if a TCP port is reachable (diagnostic).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "host": {"type": "STRING", "description": "Host, default 127.0.0.1"},
            "port": {"type": "INTEGER", "description": "TCP port"},
            "timeout": {"type": "NUMBER", "description": "Seconds timeout"},
        },
        "required": ["port"],
    },
    "handler": port_probe,
}
