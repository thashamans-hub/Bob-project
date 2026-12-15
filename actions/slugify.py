from __future__ import annotations

import re


def slugify(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or params.get("value") or "").strip().lower()
    sep = str(params.get("separator") or "-")
    if not text:
        return "Missing text."
    text = re.sub(r"[^a-z0-9]+", sep, text)
    text = re.sub(rf"{re.escape(sep)}+", sep, text).strip(sep)
    return text or "n-a"


TOOL = {
    "name": "slugify",
    "description": "Convert text to a URL/file-safe slug.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Text to slugify"},
            "separator": {"type": "STRING", "description": "Separator, default -"},
        },
        "required": ["text"],
    },
    "handler": slugify,
}
