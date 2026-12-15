from __future__ import annotations

from datetime import datetime, timezone


def time_until(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    target = str(params.get("target") or params.get("date") or params.get("to") or "").strip()
    if not target:
        return "Missing target ISO date/time."
    try:
        dt = datetime.fromisoformat(target.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        now = datetime.now(timezone.utc)
        delta = dt - now
        secs = int(delta.total_seconds())
        past = secs < 0
        s = abs(secs)
        days, rem = divmod(s, 86400)
        hrs, rem = divmod(rem, 3600)
        mins, sec = divmod(rem, 60)
        parts = []
        if days: parts.append(f"{days}d")
        if hrs or days: parts.append(f"{hrs}h")
        parts.append(f"{mins}m")
        parts.append(f"{sec}s")
        label = "ago" if past else "from now"
        return f"{' '.join(parts)} {label} (target {dt.isoformat()})."
    except Exception as e:
        return f"time_until error: {e}"


TOOL = {
    "name": "time_until",
    "description": "Calculate time until/from a target ISO datetime.",
    "parameters": {
        "type": "OBJECT",
        "properties": {"target": {"type": "STRING", "description": "Target ISO date/time"}},
        "required": ["target"],
    },
    "handler": time_until,
}
