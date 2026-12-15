from __future__ import annotations


def luhn_check(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    num = "".join(ch for ch in str(params.get("number") or params.get("value") or "") if ch.isdigit())
    if not num:
        return "Missing number."
    if len(num) < 2:
        return "Number too short."
    total = 0
    dbl = False
    for ch in reversed(num):
        d = ord(ch) - 48
        if dbl:
            d *= 2
            if d > 9:
                d -= 9
        total += d
        dbl = not dbl
    ok = (total % 10 == 0)
    return f"Luhn: {'VALID' if ok else 'INVALID'} (length {len(num)})."


TOOL = {
    "name": "luhn_check",
    "description": "Validate a number using the Luhn checksum (local only).",
    "parameters": {
        "type": "OBJECT",
        "properties": {"number": {"type": "STRING", "description": "Number to check"}},
        "required": ["number"],
    },
    "handler": luhn_check,
}
