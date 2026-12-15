from __future__ import annotations

import json


def json_to_kv(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or params.get("json") or "").strip()
    sep = str(params.get("sep") or ": ")
    if not text:
        return "Missing JSON text."
    try:
        obj = json.loads(text)
    except Exception as e:
        return f"json_to_kv parse error: {e}"
    if not isinstance(obj, dict):
        return "JSON root must be an object."
    return "\n".join(f"{k}{sep}{v}" for k, v in obj.items()) or "(empty object)"


TOOL = {
    "name": "json_to_kv",
    "description": "Convert a top-level JSON object to key/value lines.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "JSON object text"},
            "sep": {"type": "STRING", "description": "Separator (default ': ')"},
        },
        "required": ["text"],
    },
    "handler": json_to_kv,
}
