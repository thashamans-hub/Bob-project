from __future__ import annotations

from datetime import datetime, timezone, timedelta
try:
    from zoneinfo import ZoneInfo
except Exception:
    ZoneInfo = None


def datetime_tools(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "now").strip().lower()
    tz_name = str(params.get("timezone") or params.get("tz") or "").strip()
    date_a = str(params.get("date_a") or params.get("start") or "").strip()
    date_b = str(params.get("date_b") or params.get("end") or "").strip()
    fmt = str(params.get("format") or "%Y-%m-%d").strip()

    def _now():
        if tz_name and ZoneInfo:
            try:
                return datetime.now(ZoneInfo(tz_name))
            except Exception:
                pass
        return datetime.now().astimezone()

    if action in {"now", "current"}:
        dt = _now()
        return dt.strftime("%Y-%m-%d %H:%M:%S %Z (%z)")

    if action in {"iso"}:
        return _now().isoformat()

    if action in {"unix"}:
        return str(int(_now().timestamp()))

    if action in {"convert_timezone"}:
        if not tz_name:
            return "Missing timezone."
        dt = _now()
        if ZoneInfo:
            try:
                dt = dt.astimezone(ZoneInfo(tz_name))
                return dt.strftime("%Y-%m-%d %H:%M:%S %Z (%z)")
            except Exception as e:
                return f"Timezone conversion failed: {e}"
        return "zoneinfo unavailable on this Python."

    if action in {"diff_days", "date_diff"}:
        if not date_a or not date_b:
            return "Missing date_a/date_b (YYYY-MM-DD)."
        try:
            a = datetime.strptime(date_a, fmt).date()
            b = datetime.strptime(date_b, fmt).date()
            d = (b - a).days
            return f"{d} day(s) between {date_a} and {date_b}"
        except Exception as e:
            return f"Date diff failed: {e}"

    if action in {"add_days"}:
        if not date_a:
            return "Missing date_a (YYYY-MM-DD)."
        try:
            days = int(params.get("days") or 0)
            a = datetime.strptime(date_a, fmt).date()
            b = a + timedelta(days=days)
            return b.strftime(fmt)
        except Exception as e:
            return f"add_days failed: {e}"

    return "Unknown action. Use: now, iso, unix, convert_timezone, diff_days, add_days."


TOOL = {
    "name": "datetime_tools",
    "description": "Date/time utilities: current time, ISO/unix, timezone conversion, date diff, add days.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "now|iso|unix|convert_timezone|diff_days|add_days"},
            "timezone": {"type": "STRING", "description": "IANA timezone, e.g. Europe/Stockholm"},
            "date_a": {"type": "STRING", "description": "Start date YYYY-MM-DD"},
            "date_b": {"type": "STRING", "description": "End date YYYY-MM-DD"},
            "days": {"type": "INTEGER", "description": "Days to add (can be negative)"},
            "format": {"type": "STRING", "description": "Date format (default %Y-%m-%d)"},
        },
        "required": ["action"],
    },
    "handler": datetime_tools,
}
