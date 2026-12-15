from __future__ import annotations

import json


def json_pick(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or params.get("json") or "").strip()
    keys = params.get("keys") or params.get("fields") or []
    if isinstance(keys, str):
        keys = [k.strip() for k in keys.split(",") if k.strip()]
    if not text:
        return "Missing JSON text."
    if not keys:
        return "Missing keys."
    try:
        obj = json.loads(text)
    except Exception as e:
        return f"json_pick parse error: {e}"
    if not isinstance(obj, dict):
        return "JSON root must be an object."
    out = {k: obj.get(k) for k in keys}
    return json.dumps(out, ensure_ascii=False, indent=2)


TOOL = {
    "name": "json_pick",
    "description": "Pick selected keys from a JSON object.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "JSON object text"},
            "keys": {"type": "STRING", "description": "Comma-separated keys"},
        },
        "required": ["text", "keys"],
    },
    "handler": json_pick,
}
