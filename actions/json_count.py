from __future__ import annotations

import json


def json_count(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or params.get("json") or "").strip()
    if not text:
        return "Missing JSON text."
    try:
        obj = json.loads(text)
    except Exception as e:
        return f"json_count error: {e}"
    if isinstance(obj, dict):
        return f"object keys: {len(obj)}"
    if isinstance(obj, list):
        return f"array items: {len(obj)}"
    if isinstance(obj, str):
        return f"string chars: {len(obj)}"
    return f"type: {type(obj).__name__}"


TOOL = {
    "name": "json_count",
    "description": "Count keys/items/chars in JSON value.",
    "parameters": {
        "type": "OBJECT",
        "properties": {"text": {"type": "STRING", "description": "JSON text"}},
        "required": ["text"],
    },
    "handler": json_count,
}
