from __future__ import annotations

import re


def text_kebab_case(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "").strip()
    if not text:
        return "Missing text."
    s = re.sub(r"[\s_]+", "-", text)
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1-\2", s)
    s = re.sub(r"[^A-Za-z0-9\-]+", "", s)
    return re.sub(r"-+", "-", s).strip("-").lower()


TOOL = {
    "name": "text_kebab_case",
    "description": "Convert text to kebab-case.",
    "parameters": {"type": "OBJECT", "properties": {"text": {"type": "STRING"}}, "required": ["text"]},
    "handler": text_kebab_case,
}
