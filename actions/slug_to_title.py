from __future__ import annotations

import re


def slug_to_title(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or params.get("slug") or "").strip()
    if not text:
        return "Missing text."
    text = re.sub(r"[-_]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text.title()


TOOL = {
    "name": "slug_to_title",
    "description": "Convert a slug/identifier into a human-readable title.",
    "parameters": {
        "type": "OBJECT",
        "properties": {"text": {"type": "STRING", "description": "Slug or identifier"}},
        "required": ["text"],
    },
    "handler": slug_to_title,
}
