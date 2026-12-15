from __future__ import annotations

import difflib


def string_similarity(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    a = str(params.get("a") or params.get("text1") or "")
    b = str(params.get("b") or params.get("text2") or "")
    if not a and not b:
        return "Missing a/b text."
    ratio = difflib.SequenceMatcher(None, a, b).ratio()
    return f"Similarity: {ratio:.4f} ({ratio*100:.2f}%)"


TOOL = {
    "name": "string_similarity",
    "description": "Compute similarity ratio between two strings (0-1).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "a": {"type": "STRING", "description": "First string"},
            "b": {"type": "STRING", "description": "Second string"},
        },
        "required": ["a", "b"],
    },
    "handler": string_similarity,
}
