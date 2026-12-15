from __future__ import annotations

import json


def json_sort_keys(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or params.get("json") or "").strip()
    reverse = bool(params.get("reverse") or False)
    if not text:
        return "Missing JSON text."
    try:
        obj = json.loads(text)
        return json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True)
    except Exception as e:
        return f"json_sort_keys error: {e}"


TOOL = {
    "name": "json_sort_keys",
    "description": "Pretty-print JSON with sorted keys.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "JSON string"},
            "reverse": {"type": "BOOLEAN", "description": "Reserved (currently sorts ascending)"},
        },
        "required": ["text"],
    },
    "handler": json_sort_keys,
}
