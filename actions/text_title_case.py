from __future__ import annotations


def text_title_case(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "").strip()
    if not text:
        return "Missing text."
    return text.title()


TOOL = {
    "name": "text_title_case",
    "description": "Convert text to Title Case.",
    "parameters": {"type": "OBJECT", "properties": {"text": {"type": "STRING"}}, "required": ["text"]},
    "handler": text_title_case,
}
