from __future__ import annotations

import json


def _flatten(obj, prefix="", out=None):
    if out is None:
        out = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            key = f"{prefix}.{k}" if prefix else str(k)
            _flatten(v, key, out)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            key = f"{prefix}[{i}]"
            _flatten(v, key, out)
    else:
        out[prefix] = obj
    return out


def json_flatten(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or params.get("json") or "").strip()
    if not text:
        return "Missing JSON text."
    try:
        obj = json.loads(text)
        flat = _flatten(obj)
        return json.dumps(flat, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"json_flatten error: {e}"


TOOL = {
    "name": "json_flatten",
    "description": "Flatten nested JSON into dot/bracket keys.",
    "parameters": {
        "type": "OBJECT",
        "properties": {"text": {"type": "STRING", "description": "JSON string"}},
        "required": ["text"],
    },
    "handler": json_flatten,
}
