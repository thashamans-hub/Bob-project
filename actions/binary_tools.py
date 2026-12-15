from __future__ import annotations


def binary_tools(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "encode").strip().lower()
    text = str(params.get("text") or params.get("value") or "")
    if not text:
        return "Missing text."
    try:
        if action == "encode":
            return " ".join(format(b, "08b") for b in text.encode("utf-8"))
        if action == "decode":
            bits = text.replace(" ", "").replace("\n", "")
            if len(bits) % 8 != 0:
                return "Binary length must be multiple of 8."
            b = bytes(int(bits[i:i+8], 2) for i in range(0, len(bits), 8))
            return b.decode("utf-8", errors="replace")
        return "Unknown action. Use: encode, decode."
    except Exception as e:
        return f"binary_tools error: {e}"


TOOL = {
    "name": "binary_tools",
    "description": "Encode UTF-8 text to binary or decode binary to text.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "encode|decode"},
            "text": {"type": "STRING", "description": "Text or binary string"},
        },
        "required": ["action", "text"],
    },
    "handler": binary_tools,
}
