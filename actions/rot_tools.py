from __future__ import annotations

import codecs


def rot_tools(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "rot13").strip().lower()
    text = str(params.get("text") or params.get("value") or "")
    if not text:
        return "Missing text."
    try:
        if action in {"rot13", "encode", "decode"}:
            return codecs.encode(text, "rot_13")
        return "Unknown action. Use: rot13."
    except Exception as e:
        return f"rot_tools error: {e}"


TOOL = {
    "name": "rot_tools",
    "description": "Apply ROT13 to text (encode/decode same operation).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "rot13"},
            "text": {"type": "STRING", "description": "Input text"},
        },
        "required": ["text"],
    },
    "handler": rot_tools,
}
