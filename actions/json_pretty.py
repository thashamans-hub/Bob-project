from __future__ import annotations

import json


def json_pretty(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or params.get("json") or "").strip()
    indent = int(params.get("indent") or 2)
    indent = max(0, min(indent, 8))
    if not text:
        return "Missing JSON text."
    try:
        obj = json.loads(text)
        return json.dumps(obj, ensure_ascii=False, indent=indent, sort_keys=bool(params.get("sort_keys", False)))
    except Exception as e:
        return f"json_pretty error: {e}"


TOOL = {
    "name": "json_pretty",
    "description": "Pretty-print JSON text.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "JSON text"},
            "indent": {"type": "INTEGER", "description": "Indent spaces"},
            "sort_keys": {"type": "BOOLEAN"},
        },
        "required": ["text"],
    },
    "handler": json_pretty,
}
