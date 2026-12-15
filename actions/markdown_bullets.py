from __future__ import annotations


def markdown_bullets(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    text = str(params.get("text") or "").strip()
    bullet = str(params.get("bullet") or "-").strip() or "-"
    if not text:
        return "Missing text."
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    return "\n".join(f"{bullet} {l}" for l in lines) if lines else "(no lines)"


TOOL = {
    "name": "markdown_bullets",
    "description": "Convert lines to markdown bullet list.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "text": {"type": "STRING", "description": "Input text"},
            "bullet": {"type": "STRING", "description": "Bullet marker, default -"},
        },
        "required": ["text"],
    },
    "handler": markdown_bullets,
}
