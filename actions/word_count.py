from __future__ import annotations

import re


def word_count(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "")
    if not text.strip():
        return "Missing text."
    words = re.findall(r"\S+", text)
    lines = text.splitlines() or [""]
    chars = len(text)
    chars_no_space = len(re.sub(r"\s+", "", text))
    sentences = [s for s in re.split(r"[.!?]+", text) if s.strip()]
    return (
        f"words: {len(words)}\n"
        f"lines: {len(lines)}\n"
        f"chars: {chars}\n"
        f"chars_no_space: {chars_no_space}\n"
        f"sentences: {len(sentences)}"
    )


TOOL = {
    "name": "word_count",
    "description": "Count words, lines, chars, and sentences in text.",
    "parameters": {
        "type": "OBJECT",
        "properties": {"text": {"type": "STRING", "description": "Input text"}},
        "required": ["text"],
    },
    "handler": word_count,
}
