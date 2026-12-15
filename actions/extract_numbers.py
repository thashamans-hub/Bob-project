from __future__ import annotations

import re


def extract_numbers(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "")
    unique = bool(params.get("unique", False))
    if not text:
        return "Missing text."
    nums = re.findall(r"-?\d+(?:\.\d+)?", text)
    if unique:
        seen = set()
        out = []
        for n in nums:
            if n in seen:
                continue
            seen.add(n)
            out.append(n)
        nums = out
    return "\n".join(nums) if nums else "(no numbers found)"


TOOL = {
    "name": "extract_numbers",
    "description": "Extract numbers from text.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Input text"},
            "unique": {"type": "BOOLEAN", "description": "Deduplicate numbers"},
        },
        "required": ["text"],
    },
    "handler": extract_numbers,
}
