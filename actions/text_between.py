from __future__ import annotations


def text_between(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "")
    start = str(params.get("start") or params.get("left") or "")
    end = str(params.get("end") or params.get("right") or "")
    if not text:
        return "Missing text."
    if not start or not end:
        return "Missing start/end markers."
    try:
        i = text.find(start)
        if i < 0:
            return "Start marker not found."
        i += len(start)
        j = text.find(end, i)
        if j < 0:
            return "End marker not found."
        return text[i:j]
    except Exception as e:
        return f"text_between error: {e}"


TOOL = {
    "name": "text_between",
    "description": "Extract text between two markers.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Input text"},
            "start": {"type": "STRING", "description": "Start marker"},
            "end": {"type": "STRING", "description": "End marker"},
        },
        "required": ["text", "start", "end"],
    },
    "handler": text_between,
}
