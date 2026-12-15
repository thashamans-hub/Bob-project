from __future__ import annotations


def percent_tools(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "of").strip().lower()
    try:
        if action in {"of", "percent_of"}:
            pct = float(params.get("percent", 0))
            value = float(params.get("value", 0))
            return str((pct / 100.0) * value)
        if action in {"change", "delta"}:
            old = float(params.get("old", 0))
            new = float(params.get("new", 0))
            if old == 0:
                return "Cannot compute percent change from 0."
            change = ((new - old) / abs(old)) * 100.0
            return f"{change:.2f}%"
        if action in {"what_percent", "ratio"}:
            part = float(params.get("part", 0))
            whole = float(params.get("whole", 0))
            if whole == 0:
                return "Cannot compute percent of 0."
            return f"{(part / whole) * 100.0:.2f}%"
        return "Unknown action. Use: of, change, what_percent."
    except Exception as e:
        return f"percent_tools error: {e}"


TOOL = {
    "name": "percent_tools",
    "description": "Percent calculations: of, change, what_percent.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "of|change|what_percent"},
            "percent": {"type": "NUMBER"}, "value": {"type": "NUMBER"},
            "old": {"type": "NUMBER"}, "new": {"type": "NUMBER"},
            "part": {"type": "NUMBER"}, "whole": {"type": "NUMBER"},
        },
        "required": ["action"],
    },
    "handler": percent_tools,
}
