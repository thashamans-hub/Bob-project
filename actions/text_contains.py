from __future__ import annotations


def text_contains(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "")
    query = str(params.get("query") or params.get("pattern") or "")
    ignore_case = bool(params.get("ignore_case") or True)
    if not query:
        return "Missing query."
    hay = text.lower() if ignore_case else text
    needle = query.lower() if ignore_case else query
    return "true" if needle in hay else "false"


TOOL = {
    "name": "text_contains",
    "description": "Check if text contains a query string (case-insensitive by default).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Input text"},
            "query": {"type": "STRING", "description": "Search string"},
            "ignore_case": {"type": "BOOLEAN", "description": "Default true"},
        },
        "required": ["text", "query"],
    },
    "handler": text_contains,
}
