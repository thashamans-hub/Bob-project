from __future__ import annotations

from urllib.parse import quote, quote_plus, unquote, unquote_plus


def url_encode_decode(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or params.get("value") or "")
    mode = str(params.get("mode") or "encode").strip().lower()
    plus = bool(params.get("plus", True))
    if not text:
        return "Missing text."
    if mode in {"encode"}:
        return quote_plus(text) if plus else quote(text, safe="")
    if mode in {"decode"}:
        return unquote_plus(text) if plus else unquote(text)
    return "Unknown mode. Use encode or decode."


TOOL = {
    "name": "url_encode_decode",
    "description": "URL encode or decode text.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Text to encode/decode"},
            "mode": {"type": "STRING", "description": "encode|decode"},
            "plus": {"type": "BOOLEAN", "description": "Use + for spaces (default true)"},
        },
        "required": ["text"],
    },
    "handler": url_encode_decode,
}
