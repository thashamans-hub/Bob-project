from __future__ import annotations

import textwrap


def text_wrap(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "")
    width = int(params.get("width") or 80)
    width = max(10, min(width, 200))
    if not text:
        return "Missing text."
    return textwrap.fill(text, width=width)


TOOL = {
    "name": "text_wrap",
    "description": "Wrap text to a given width.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Input text"},
            "width": {"type": "INTEGER", "description": "Wrap width (10-200, default 80)"},
        },
        "required": ["text"],
    },
    "handler": text_wrap,
}
