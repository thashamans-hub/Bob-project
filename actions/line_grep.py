from __future__ import annotations

import re


def line_grep(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "")
    pattern = str(params.get("pattern") or params.get("query") or "")
    invert = bool(params.get("invert") or False)
    use_regex = bool(params.get("regex") or False)
    ignore_case = bool(params.get("ignore_case") or True)
    if not pattern:
        return "Missing pattern/query."
    lines = text.splitlines()
    try:
        out = []
        flags = re.IGNORECASE if ignore_case else 0
        rx = re.compile(pattern, flags) if use_regex else None
        for l in lines:
            match = bool(rx.search(l)) if rx else (pattern.lower() in l.lower() if ignore_case else pattern in l)
            if invert:
                match = not match
            if match:
                out.append(l)
        return "\n".join(out[:500]) if out else "No matching lines."
    except Exception as e:
        return f"line_grep error: {e}"


TOOL = {
    "name": "line_grep",
    "description": "Filter lines by text/regex match (supports invert, ignore_case).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Input text"},
            "pattern": {"type": "STRING", "description": "Search pattern"},
            "regex": {"type": "BOOLEAN", "description": "Treat pattern as regex"},
            "invert": {"type": "BOOLEAN", "description": "Return non-matching lines"},
            "ignore_case": {"type": "BOOLEAN", "description": "Case-insensitive (default true)"},
        },
        "required": ["text", "pattern"],
    },
    "handler": line_grep,
}
