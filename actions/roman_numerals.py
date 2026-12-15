from __future__ import annotations

_MAP = [(1000,"M"),(900,"CM"),(500,"D"),(400,"CD"),(100,"C"),(90,"XC"),(50,"L"),(40,"XL"),(10,"X"),(9,"IX"),(5,"V"),(4,"IV"),(1,"I")]
_REV = {"I":1,"V":5,"X":10,"L":50,"C":100,"D":500,"M":1000}


def roman_numerals(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "to_roman").strip().lower()
    value = params.get("value")
    try:
        if action in {"to_roman", "from_int", "int_to_roman"}:
            n = int(value)
            if n <= 0 or n > 3999:
                return "Supported integer range: 1-3999."
            out = []
            for v, s in _MAP:
                while n >= v:
                    out.append(s); n -= v
            return "".join(out)
        if action in {"from_roman", "to_int", "roman_to_int"}:
            s = str(value or "").strip().upper()
            if not s or any(c not in _REV for c in s):
                return "Invalid roman numeral."
            total = 0
            prev = 0
            for c in reversed(s):
                v = _REV[c]
                if v < prev:
                    total -= v
                else:
                    total += v
                    prev = v
            return str(total)
        return "Unknown action. Use: to_roman, from_roman."
    except Exception as e:
        return f"roman_numerals error: {e}"


TOOL = {
    "name": "roman_numerals",
    "description": "Convert integers to Roman numerals and back (1-3999).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "to_roman|from_roman"},
            "value": {"type": "STRING", "description": "Integer or roman numeral"},
        },
        "required": ["action", "value"],
    },
    "handler": roman_numerals,
}
