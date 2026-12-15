from __future__ import annotations

from datetime import datetime, timezone


def time_now_iso(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    utc = bool(params.get("utc", False))
    if utc:
        return datetime.now(timezone.utc).isoformat()
    return datetime.now().astimezone().isoformat()


TOOL = {
    "name": "time_now_iso",
    "description": "Return current time as ISO-8601 string (local or UTC).",
    "parameters": {
        "type": "OBJECT",
        "properties": {"utc": {"type": "BOOLEAN", "description": "Use UTC (default false)"}},
    },
    "handler": time_now_iso,
}
