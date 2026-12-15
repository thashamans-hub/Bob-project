from __future__ import annotations

import re


def text_camel_case(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "").strip()
    pascal = bool(params.get("pascal", False))
    if not text:
        return "Missing text."
    parts = re.split(r"[^A-Za-z0-9]+", text)
    parts = [p for p in parts if p]
    if not parts:
        return ""
    out = []
    for i, p in enumerate(parts):
        if i == 0 and not pascal:
            out.append(p[:1].lower() + p[1:])
        else:
            out.append(p[:1].upper() + p[1:])
    return "".join(out)


TOOL = {
    "name": "text_camel_case",
    "description": "Convert text to camelCase or PascalCase.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING"},
            "pascal": {"type": "BOOLEAN", "description": "Use PascalCase when true"},
        },
        "required": ["text"],
    },
    "handler": text_camel_case,
}
