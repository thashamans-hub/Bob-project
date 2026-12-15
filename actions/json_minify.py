from __future__ import annotations

import json


def json_minify(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or params.get("json") or "").strip()
    if not text:
        return "Missing JSON text."
    try:
        obj = json.loads(text)
        return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    except Exception as e:
        return f"json_minify error: {e}"


TOOL = {
    "name": "json_minify",
    "description": "Minify JSON text.",
    "parameters": {
        "type": "OBJECT",
        "properties": {"text": {"type": "STRING", "description": "JSON text"}},
        "required": ["text"],
    },
    "handler": json_minify,
}
