from __future__ import annotations

import re


def extract_urls(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "")
    unique = bool(params.get("unique") or True)
    if not text:
        return "Missing text."
    found = re.findall(r"https?://[^\s<>\"]+", text)
    if unique:
        seen = set(); out=[]
        for x in found:
            if x not in seen:
                seen.add(x); out.append(x)
        found = out
    return "\n".join(found) if found else "No URLs found."


TOOL = {
    "name": "extract_urls",
    "description": "Extract http/https URLs from text.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Input text"},
            "unique": {"type": "BOOLEAN", "description": "Deduplicate (default true)"},
        },
        "required": ["text"],
    },
    "handler": extract_urls,
}
