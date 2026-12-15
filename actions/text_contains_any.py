from __future__ import annotations


def text_contains_any(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "")
    needles = params.get("needles") or params.get("values") or []
    if isinstance(needles, str):
        needles = [n.strip() for n in needles.split(",") if n.strip()]
    case_sensitive = bool(params.get("case_sensitive", False))
    if not text:
        return "Missing text."
    if not needles:
        return "Missing needles."
    hay = text if case_sensitive else text.lower()
    found = []
    for n in needles:
        nn = str(n)
        h = nn if case_sensitive else nn.lower()
        if h in hay:
            found.append(nn)
    return "FOUND: " + ", ".join(found) if found else "NOT FOUND"


TOOL = {
    "name": "text_contains_any",
    "description": "Check if text contains any of the provided needles.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Input text"},
            "needles": {"type": "STRING", "description": "Comma-separated needles"},
            "case_sensitive": {"type": "BOOLEAN"},
        },
        "required": ["text", "needles"],
    },
    "handler": text_contains_any,
}