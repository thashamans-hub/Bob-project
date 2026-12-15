from __future__ import annotations


def text_pad(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "")
    width = int(params.get("width") or 0)
    side = str(params.get("side") or "left").lower()
    fill = str(params.get("fill") or " ")
    if not text:
        return "Missing text."
    if width <= 0:
        return "Missing/invalid width."
    if not fill:
        fill = " "
    fill = fill[0]
    if side == "right":
        return text.ljust(width, fill)
    if side == "center":
        return text.center(width, fill)
    return text.rjust(width, fill)


TOOL = {
    "name": "text_pad",
    "description": "Pad text left/right/center to width.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING"},
            "width": {"type": "INTEGER"},
            "side": {"type": "STRING", "description": "left|right|center"},
            "fill": {"type": "STRING"},
        },
        "required": ["text", "width"],
    },
    "handler": text_pad,
}
