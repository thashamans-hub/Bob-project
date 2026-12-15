from __future__ import annotations

import base64


def base32_tools(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "encode").strip().lower()
    text = str(params.get("text") or params.get("value") or "")
    try:
        if action == "encode":
            return base64.b32encode(text.encode("utf-8")).decode("ascii")
        if action == "decode":
            return base64.b32decode(text.encode("utf-8"), casefold=True).decode("utf-8", errors="replace")
        return "Unknown action. Use: encode, decode."
    except Exception as e:
        return f"base32 error: {e}"


TOOL = {
    "name": "base32_tools",
    "description": "Encode or decode UTF-8 text as Base32.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "encode|decode"},
            "text": {"type": "STRING", "description": "Text to encode/decode"},
        },
        "required": ["action", "text"],
    },
    "handler": base32_tools,
}
