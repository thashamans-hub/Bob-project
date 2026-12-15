from __future__ import annotations

import re


def _clamp(x, a=0, b=255):
    return max(a, min(b, int(round(x))))


def _hex_to_rgb(h: str):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    if len(h) != 6:
        return None
    try:
        return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
    except Exception:
        return None


def _rgb_to_hex(r, g, b):
    return "#{:02x}{:02x}{:02x}".format(_clamp(r), _clamp(g), _clamp(b))


def color_tools(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "hex_to_rgb").strip().lower()
    value = str(params.get("value") or params.get("hex") or "").strip()
    r = params.get("r"); g = params.get("g"); b = params.get("b")

    if action in {"hex_to_rgb", "to_rgb"}:
        rgb = _hex_to_rgb(value)
        if not rgb:
            return "Invalid hex color."
        return f"rgb({rgb[0]}, {rgb[1]}, {rgb[2]})"

    if action in {"rgb_to_hex", "to_hex"}:
        try:
            return _rgb_to_hex(float(r), float(g), float(b))
        except Exception:
            return "Missing/invalid r,g,b."

    if action in {"invert"}:
        rgb = _hex_to_rgb(value)
        if not rgb:
            return "Invalid hex color."
        inv = tuple(255 - c for c in rgb)
        return _rgb_to_hex(*inv)

    if action in {"lighten", "darken"}:
        rgb = _hex_to_rgb(value)
        if not rgb:
            return "Invalid hex color."
        factor = float(params.get("factor") or 0.2)
        factor = max(0.0, min(1.0, factor))
        if action == "lighten":
            out = tuple(c + (255 - c) * factor for c in rgb)
        else:
            out = tuple(c * (1 - factor) for c in rgb)
        return _rgb_to_hex(*out)

    return "Unknown action. Use: hex_to_rgb, rgb_to_hex, invert, lighten, darken."


TOOL = {
    "name": "color_tools",
    "description": "Color utilities: hex<->rgb, invert, lighten, darken.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "hex_to_rgb|rgb_to_hex|invert|lighten|darken"},
            "value": {"type": "STRING", "description": "Hex color, e.g. #00d4ff"},
            "r": {"type": "NUMBER"}, "g": {"type": "NUMBER"}, "b": {"type": "NUMBER"},
            "factor": {"type": "NUMBER", "description": "0..1 for lighten/darken (default 0.2)"},
        },
        "required": ["action"],
    },
    "handler": color_tools,
}
