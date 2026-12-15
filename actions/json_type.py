from __future__ import annotations

import json


def json_type(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or params.get("json") or "").strip()
    if not text:
        return "Missing JSON text."
    try:
        obj = json.loads(text)
    except Exception as e:
        return f"json_type error: {e}"
    t = type(obj).__name__
    extra = ""
    if isinstance(obj, dict):
        extra = f", keys={len(obj)}"
    elif isinstance(obj, list):
        extra = f", items={len(obj)}"
    elif isinstance(obj, str):
        extra = f", chars={len(obj)}"
    return f"{t}{extra}"


TOOL = {
    "name": "json_type",
    "description": "Report JSON value type and basic size.",
    "parameters": {"type": "OBJECT", "properties": {"text": {"type": "STRING"}}, "required": ["text"]},
    "handler": json_type,
}
