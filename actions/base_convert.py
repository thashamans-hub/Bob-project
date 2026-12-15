from __future__ import annotations


def base_convert(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    value = str(params.get("value") or "").strip()
    from_base = int(params.get("from_base") or 10)
    to_base = int(params.get("to_base") or 16)
    if not value:
        return "Missing value."
    if from_base not in (2, 8, 10, 16) or to_base not in (2, 8, 10, 16):
        return "Supported bases: 2, 8, 10, 16."
    try:
        n = int(value, from_base)
        sign = "-" if n < 0 else ""
        n = abs(n)
        if to_base == 10:
            out = str(n)
        elif to_base == 16:
            out = format(n, "x")
        elif to_base == 8:
            out = format(n, "o")
        else:
            out = format(n, "b")
        return f"{sign}{out}"
    except Exception as e:
        return f"base_convert error: {e}"


TOOL = {
    "name": "base_convert",
    "description": "Convert numbers between bases 2,8,10,16.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "value": {"type": "STRING", "description": "Input number"},
            "from_base": {"type": "INTEGER", "description": "2|8|10|16"},
            "to_base": {"type": "INTEGER", "description": "2|8|10|16"},
        },
        "required": ["value", "from_base", "to_base"],
    },
    "handler": base_convert,
}
