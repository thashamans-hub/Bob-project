from __future__ import annotations


def lines_filter(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "")
    needle = str(params.get("contains") or params.get("match") or "")
    mode = str(params.get("mode") or "include").strip().lower()
    case_sensitive = bool(params.get("case_sensitive", False))
    if not text:
        return "Missing text."
    if not needle:
        return "Missing contains/match."
    n = needle if case_sensitive else needle.lower()
    out = []
    for line in text.splitlines():
        hay = line if case_sensitive else line.lower()
        hit = n in hay
        if (mode == "exclude" and not hit) or (mode != "exclude" and hit):
            out.append(line)
    return "\n".join(out) if out else "(no matching lines)"


TOOL = {
    "name": "lines_filter",
    "description": "Filter lines by contains match (include/exclude).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Input text"},
            "contains": {"type": "STRING", "description": "Match string"},
            "mode": {"type": "STRING", "description": "include|exclude"},
            "case_sensitive": {"type": "BOOLEAN"},
        },
        "required": ["text", "contains"],
    },
    "handler": lines_filter,
}
