from __future__ import annotations

import re


def extract_emails(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "")
    unique = bool(params.get("unique") or True)
    if not text:
        return "Missing text."
    found = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    if unique:
        seen = set(); out = []
        for x in found:
            if x.lower() not in seen:
                seen.add(x.lower()); out.append(x)
        found = out
    return "\n".join(found) if found else "No emails found."


TOOL = {
    "name": "extract_emails",
    "description": "Extract email addresses from text.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Input text"},
            "unique": {"type": "BOOLEAN", "description": "Deduplicate (default true)"},
        },
        "required": ["text"],
    },
    "handler": extract_emails,
}
