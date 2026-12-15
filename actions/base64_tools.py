from __future__ import annotations

import base64


def base64_tools(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "encode").strip().lower()
    text = params.get("text")
    if text is None:
        text = params.get("value") or ""
    text = str(text)

    try:
        if action in {"encode", "b64encode"}:
            out = base64.b64encode(text.encode("utf-8")).decode("ascii")
            return out
        if action in {"decode", "b64decode"}:
            raw = base64.b64decode(text.encode("utf-8"), validate=False)
            return raw.decode("utf-8", errors="replace")
        return "Unknown action. Use: encode, decode."
    except Exception as e:
        return f"base64 error: {e}"


TOOL = {
    "name": "base64_tools",
    "description": "Encode or decode UTF-8 text as Base64.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "encode|decode"},
            "text": {"type": "STRING", "description": "Text to encode/decode"},
        },
        "required": ["action", "text"],
    },
    "handler": base64_tools,
}
