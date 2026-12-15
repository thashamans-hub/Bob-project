from __future__ import annotations

from datetime import datetime


def date_diff(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    a = str(params.get("from") or params.get("start") or params.get("date1") or "").strip()
    b = str(params.get("to") or params.get("end") or params.get("date2") or "").strip()
    if not a or not b:
        return "Missing from/to dates (ISO format, e.g. 2026-01-01)."
    try:
        da = datetime.fromisoformat(a.replace("Z", "+00:00"))
        db = datetime.fromisoformat(b.replace("Z", "+00:00"))
        delta = db - da
        secs = int(delta.total_seconds())
        days = delta.days
        hours = secs // 3600
        mins = secs // 60
        return f"Difference: {days} days ({hours} hours, {mins} minutes, {secs} seconds)."
    except Exception as e:
        return f"date_diff error: {e}"


TOOL = {
    "name": "date_diff",
    "description": "Calculate difference between two ISO dates/times.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "from": {"type": "STRING", "description": "Start ISO date/time"},
            "to": {"type": "STRING", "description": "End ISO date/time"},
        },
        "required": ["from", "to"],
    },
    "handler": date_diff,
}
