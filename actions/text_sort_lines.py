from __future__ import annotations


def text_sort_lines(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "")
    reverse = bool(params.get("reverse", False))
    case_sensitive = bool(params.get("case_sensitive", False))
    if not text:
        return "Missing text."
    lines = text.splitlines()
    key = (lambda s: s) if case_sensitive else (lambda s: s.lower())
    return "\n".join(sorted(lines, key=key, reverse=reverse))


TOOL = {
    "name": "text_sort_lines",
    "description": "Sort lines alphabetically.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Input text"},
            "reverse": {"type": "BOOLEAN"},
            "case_sensitive": {"type": "BOOLEAN"},
        },
        "required": ["text"],
    },
    "handler": text_sort_lines,
}
