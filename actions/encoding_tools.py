from __future__ import annotations


def encoding_tools(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "info").strip().lower()
    text = str(params.get("text") or "")
    if action == "info":
        b = text.encode("utf-8")
        return f"chars={len(text)} utf8_bytes={len(b)} utf16_codeunits={len(text.encode('utf-16-le'))//2}"
    if action == "to_hex":
        return text.encode("utf-8").hex()
    if action == "from_hex":
        hx = text.replace(" ", "").replace("\n", "")
        return bytes.fromhex(hx).decode("utf-8", errors="replace")
    return "Unknown action. Use: info, to_hex, from_hex."


TOOL = {
    "name": "encoding_tools",
    "description": "Text encoding helpers: info, to_hex, from_hex (UTF-8).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "info|to_hex|from_hex"},
            "text": {"type": "STRING", "description": "Input text/hex"},
        },
        "required": ["action", "text"],
    },
    "handler": encoding_tools,
}
