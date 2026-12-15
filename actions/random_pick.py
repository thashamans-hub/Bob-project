from __future__ import annotations

import random


def random_pick(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    items = params.get("items") or []
    if isinstance(items, str):
        # split by comma/newline
        items = [x.strip() for x in (items.splitlines() if "\n" in items else items.split(",")) if x.strip()]
    if not isinstance(items, list) or not items:
        return "Missing items."
    count = int(params.get("count") or 1)
    count = max(1, min(count, len(items)))
    seed = params.get("seed")
    rng = random.Random(seed) if seed is not None else random
    picks = rng.sample(items, k=count) if count <= len(items) else items
    return "\n".join(map(str, picks))


TOOL = {
    "name": "random_pick",
    "description": "Pick random item(s) from a list or comma/newline string.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "items": {"type": "ARRAY", "items": {"type": "STRING"}, "description": "Items to pick from"},
            "count": {"type": "INTEGER", "description": "Number of picks"},
            "seed": {"type": "INTEGER", "description": "Optional seed"},
        },
        "required": ["items"],
    },
    "handler": random_pick,
}
