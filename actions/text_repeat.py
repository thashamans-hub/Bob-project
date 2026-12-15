from __future__ import annotations


def text_repeat(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "")
    count = int(params.get("count") or 1)
    sep = str(params.get("separator") or "\n")
    count = max(1, min(count, 200))
    if not text:
        return "Missing text."
    return sep.join([text] * count)


TOOL = {
    "name": "text_repeat",
    "description": "Repeat text N times with a separator (limited).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Text to repeat"},
            "count": {"type": "INTEGER", "description": "Times (1-200)"},
            "separator": {"type": "STRING", "description": "Separator, default newline"},
        },
        "required": ["text"],
    },
    "handler": text_repeat,
}
