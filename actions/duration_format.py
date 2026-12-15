from __future__ import annotations


def duration_format(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    try:
        secs = float(params.get("seconds") or params.get("value") or 0)
    except Exception:
        return "Missing/invalid seconds."
    sign = "-" if secs < 0 else ""
    s = int(abs(secs))
    d, rem = divmod(s, 86400)
    h, rem = divmod(rem, 3600)
    m, sec = divmod(rem, 60)
    parts = []
    if d: parts.append(f"{d}d")
    if h or d: parts.append(f"{h}h")
    if m or h or d: parts.append(f"{m}m")
    parts.append(f"{sec}s")
    return sign + " ".join(parts)


TOOL = {
    "name": "duration_format",
    "description": "Format seconds into human-readable duration.",
    "parameters": {
        "type": "OBJECT",
        "properties": {"seconds": {"type": "NUMBER", "description": "Duration in seconds"}},
        "required": ["seconds"],
    },
    "handler": duration_format,
}
