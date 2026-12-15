from __future__ import annotations

import re


def text_snake_case(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "").strip()
    if not text:
        return "Missing text."
    s = re.sub(r"[\s\-]+", "_", text)
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s)
    s = re.sub(r"[^A-Za-z0-9_]+", "", s)
    return re.sub(r"_+", "_", s).strip("_").lower()


TOOL = {
    "name": "text_snake_case",
    "description": "Convert text to snake_case.",
    "parameters": {"type": "OBJECT", "properties": {"text": {"type": "STRING"}}, "required": ["text"]},
    "handler": text_snake_case,
}
