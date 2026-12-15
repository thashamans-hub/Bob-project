from __future__ import annotations

import re


def hex_rgb(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    value = str(params.get("value") or params.get("hex") or params.get("rgb") or "").strip()
    if not value:
        return "Missing value."
    m = re.fullmatch(r"#?([0-9a-fA-F]{6})", value)
    if m:
        h = m.group(1)
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        return f"rgb({r}, {g}, {b})"
    m = re.fullmatch(r"rgb\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)", value, re.I)
    if m:
        r, g, b = (int(m.group(1)), int(m.group(2)), int(m.group(3)))
        if any(x > 255 for x in (r, g, b)):
            return "RGB values must be 0-255."
        return "#{:02x}{:02x}{:02x}".format(r, g, b)
    return "Provide #RRGGBB or rgb(r,g,b)."


TOOL = {
    "name": "hex_rgb",
    "description": "Convert between #RRGGBB and rgb(r,g,b).",
    "parameters": {
        "type": "OBJECT",
        "properties": {"value": {"type": "STRING", "description": "Hex or rgb(...) value"}},
        "required": ["value"],
    },
    "handler": hex_rgb,
}
