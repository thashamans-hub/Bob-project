from __future__ import annotations


def text_truncate(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "")
    length = int(params.get("length") or params.get("max") or 100)
    suffix = str(params.get("suffix") or "...")
    length = max(0, min(length, 10000))
    if len(text) <= length:
        return text
    if length <= len(suffix):
        return text[:length]
    return text[: length - len(suffix)] + suffix


TOOL = {
    "name": "text_truncate",
    "description": "Truncate text to a max length with suffix.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Input text"},
            "length": {"type": "INTEGER", "description": "Max length"},
            "suffix": {"type": "STRING", "description": "Suffix, default ..."},
        },
        "required": ["text", "length"],
    },
    "handler": text_truncate,
}
