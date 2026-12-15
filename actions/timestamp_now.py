from __future__ import annotations

from datetime import datetime, timezone


def timestamp_now(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    fmt = str(params.get("format") or "iso").strip().lower()
    now = datetime.now(timezone.utc).astimezone()
    if fmt in {"unix", "epoch"}:
        return str(int(now.timestamp()))
    if fmt in {"unix_ms", "epoch_ms"}:
        return str(int(now.timestamp() * 1000))
    if fmt in {"date"}:
        return now.date().isoformat()
    if fmt in {"time"}:
        return now.strftime("%H:%M:%S")
    if fmt in {"human"}:
        return now.strftime("%Y-%m-%d %H:%M:%S %Z")
    return now.isoformat()


TOOL = {
    "name": "timestamp_now",
    "description": "Get current timestamp in iso/unix/unix_ms/date/time/human format.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "format": {"type": "STRING", "description": "iso|unix|unix_ms|date|time|human"},
        },
    },
    "handler": timestamp_now,
}
