from __future__ import annotations

import json


def _clean(x):
    if isinstance(x, dict):
        return {k: _clean(v) for k, v in x.items() if v is not None}
    if isinstance(x, list):
        return [_clean(v) for v in x if v is not None]
    return x


def json_remove_nulls(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or params.get("json") or "").strip()
    if not text:
        return "Missing JSON text."
    try:
        obj = json.loads(text)
        return json.dumps(_clean(obj), ensure_ascii=False, indent=2)
    except Exception as e:
        return f"json_remove_nulls error: {e}"


TOOL = {
    "name": "json_remove_nulls",
    "description": "Remove null values from JSON objects/arrays recursively.",
    "parameters": {"type": "OBJECT", "properties": {"text": {"type": "STRING"}}, "required": ["text"]},
    "handler": json_remove_nulls,
}
