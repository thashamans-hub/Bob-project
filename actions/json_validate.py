from __future__ import annotations

import json


def json_validate(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or params.get("json") or "").strip()
    if not text:
        return "Missing JSON text."
    try:
        obj = json.loads(text)
        kind = type(obj).__name__
        extra = ""
        if isinstance(obj, dict):
            extra = f", keys={len(obj)}"
        elif isinstance(obj, list):
            extra = f", items={len(obj)}"
        return f"VALID JSON ({kind}{extra})"
    except Exception as e:
        return f"INVALID JSON: {e}"


TOOL = {
    "name": "json_validate",
    "description": "Validate JSON text and report type/size.",
    "parameters": {
        "type": "OBJECT",
        "properties": {"text": {"type": "STRING", "description": "JSON text to validate"}},
        "required": ["text"],
    },
    "handler": json_validate,
}
