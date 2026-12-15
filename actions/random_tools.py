from __future__ import annotations

import random
import secrets


def random_tools(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "number").strip().lower()
    low = int(params.get("min", params.get("low", 1)))
    high = int(params.get("max", params.get("high", 100)))
    items = params.get("items") or params.get("choices") or []

    if action in {"number", "int", "randint"}:
        if low > high:
            low, high = high, low
        return str(random.randint(low, high))

    if action in {"coin", "coin_flip"}:
        return secrets.choice(["heads", "tails"])

    if action in {"dice", "roll"}:
        sides = int(params.get("sides") or 6)
        count = int(params.get("count") or 1)
        sides = max(2, min(sides, 1000))
        count = max(1, min(count, 50))
        rolls = [random.randint(1, sides) for _ in range(count)]
        return f"rolls={rolls}, total={sum(rolls)}"

    if action in {"pick", "choice"}:
        if isinstance(items, str):
            items = [x.strip() for x in items.split(",") if x.strip()]
        if not isinstance(items, list) or not items:
            return "Missing items for pick."
        return str(secrets.choice(items))

    if action in {"shuffle"}:
        if isinstance(items, str):
            items = [x.strip() for x in items.split(",") if x.strip()]
        if not isinstance(items, list) or not items:
            return "Missing items for shuffle."
        arr = list(items)
        random.shuffle(arr)
        return ", ".join(map(str, arr))

    return "Unknown action. Use: number, coin, dice, pick, shuffle."


TOOL = {
    "name": "random_tools",
    "description": "Random utilities: number, coin flip, dice roll, pick from list, shuffle.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "number|coin|dice|pick|shuffle"},
            "min": {"type": "INTEGER", "description": "Min for number (default 1)"},
            "max": {"type": "INTEGER", "description": "Max for number (default 100)"},
            "sides": {"type": "INTEGER", "description": "Dice sides (default 6)"},
            "count": {"type": "INTEGER", "description": "Dice count (default 1)"},
            "items": {"type": "ARRAY", "items": {"type": "STRING"}, "description": "Items for pick/shuffle"},
        },
        "required": ["action"],
    },
    "handler": random_tools,
}
