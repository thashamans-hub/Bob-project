from __future__ import annotations

import re


def markdown_tools(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "strip").strip().lower()
    text = str(params.get("text") or params.get("content") or "")

    if action in {"strip", "to_text"}:
        t = re.sub(r"```.*?```", "", text, flags=re.S)
        t = re.sub(r"`([^`]+)`", r"\1", t)
        t = re.sub(r"!\[([^\]]*)\]\([^)]+\)", r"\1", t)
        t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)
        t = re.sub(r"^#{1,6}\s*", "", t, flags=re.M)
        t = re.sub(r"[*_~]{1,3}", "", t)
        t = re.sub(r"^\s*[-*+]\s+", "", t, flags=re.M)
        t = re.sub(r"\n{3,}", "\n\n", t)
        return t.strip()

    if action in {"extract_links"}:
        links = re.findall(r"\[([^\]]+)\]\(([^)]+)\)", text)
        if not links:
            return "No markdown links found."
        return "\n".join(f"{label} -> {url}" for label, url in links)

    if action in {"extract_headings"}:
        hs = re.findall(r"^(#{1,6})\s+(.*)$", text, flags=re.M)
        if not hs:
            return "No headings found."
        return "\n".join(f"{len(h)} {'#'*len(h)} {title.strip()}" for h, title in hs)

    return "Unknown action. Use: strip, extract_links, extract_headings."


TOOL = {
    "name": "markdown_tools",
    "description": "Markdown utilities: strip to plain text, extract links, extract headings.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "strip|extract_links|extract_headings"},
            "text": {"type": "STRING", "description": "Markdown text"},
        },
        "required": ["action", "text"],
    },
    "handler": markdown_tools,
}
