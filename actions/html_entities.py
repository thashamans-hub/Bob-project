from __future__ import annotations

import html


def html_entities(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "escape").strip().lower()
    text = str(params.get("text") or params.get("value") or "")
    if not text:
        return "Missing text."
    try:
        if action in {"escape", "encode"}:
            return html.escape(text, quote=True)
        if action in {"unescape", "decode"}:
            return html.unescape(text)
        return "Unknown action. Use: escape, unescape."
    except Exception as e:
        return f"html_entities error: {e}"


TOOL = {
    "name": "html_entities",
    "description": "Escape or unescape HTML entities.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "escape|unescape"},
            "text": {"type": "STRING", "description": "Input text"},
        },
        "required": ["action", "text"],
    },
    "handler": html_entities,
}
