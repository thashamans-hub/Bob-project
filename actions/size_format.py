from __future__ import annotations


def size_format(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    try:
        n = float(params.get("bytes") or params.get("value") or 0)
    except Exception:
        return "Missing/invalid bytes value."
    units = ["B", "KB", "MB", "GB", "TB", "PB"]
    i = 0
    sign = "-" if n < 0 else ""
    n = abs(n)
    while n >= 1024 and i < len(units) - 1:
        n /= 1024.0
        i += 1
    if i == 0:
        return f"{sign}{int(n)} {units[i]}"
    return f"{sign}{n:.2f} {units[i]}"


TOOL = {
    "name": "size_format",
    "description": "Format byte count as human-readable size (B/KB/MB/GB/TB).",
    "parameters": {
        "type": "OBJECT",
        "properties": {"bytes": {"type": "NUMBER", "description": "Byte count"}},
        "required": ["bytes"],
    },
    "handler": size_format,
}
