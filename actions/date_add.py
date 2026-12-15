from __future__ import annotations

from datetime import datetime, timedelta, timezone


def date_add(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    base = str(params.get("date") or params.get("base") or "").strip()
    days = float(params.get("days") or 0)
    hours = float(params.get("hours") or 0)
    minutes = float(params.get("minutes") or 0)
    seconds = float(params.get("seconds") or 0)
    if not base:
        return "Missing base date (ISO)."
    try:
        dt = datetime.fromisoformat(base.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        out = dt + timedelta(days=days, hours=hours, minutes=minutes, seconds=seconds)
        return out.isoformat()
    except Exception as e:
        return f"date_add error: {e}"


TOOL = {
    "name": "date_add",
    "description": "Add/subtract days/hours/minutes/seconds to an ISO date.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "date": {"type": "STRING", "description": "Base ISO date/time"},
            "days": {"type": "NUMBER"}, "hours": {"type": "NUMBER"},
            "minutes": {"type": "NUMBER"}, "seconds": {"type": "NUMBER"},
        },
        "required": ["date"],
    },
    "handler": date_add,
}
