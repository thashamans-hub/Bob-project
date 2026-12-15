from __future__ import annotations

import re
import hashlib
import base64


def text_tools(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "stats").strip().lower()
    text = str(params.get("text") or params.get("content") or "")

    if action in {"stats", "count"}:
        words = len(re.findall(r"\S+", text))
        lines = 0 if text == "" else len(text.splitlines())
        chars = len(text)
        return f"chars={chars}, words={words}, lines={lines}"

    if action in {"upper", "uppercase"}:
        return text.upper()
    if action in {"lower", "lowercase"}:
        return text.lower()
    if action in {"title"}:
        return text.title()
    if action in {"strip"}:
        return text.strip()

    if action in {"slugify"}:
        s = text.lower().strip()
        s = re.sub(r"[^a-z0-9\s-]", "", s)
        s = re.sub(r"[\s_-]+", "-", s).strip("-")
        return s or "(empty)"

    if action in {"dedupe_lines"}:
        seen = set()
        out = []
        for line in text.splitlines():
            k = line.strip()
            if k in seen:
                continue
            seen.add(k)
            out.append(line)
        return "\n".join(out)

    if action in {"extract_urls"}:
        urls = re.findall(r"https?://[^\s<>\"]+", text)
        return "\n".join(urls) if urls else "No URLs found."
    if action in {"extract_emails"}:
        emails = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
        return "\n".join(emails) if emails else "No emails found."

    if action in {"base64_encode"}:
        return base64.b64encode(text.encode("utf-8")).decode("ascii")
    if action in {"base64_decode"}:
        try:
            return base64.b64decode(text.encode("ascii"), validate=False).decode("utf-8", errors="replace")
        except Exception as e:
            return f"base64_decode failed: {e}"

    if action in {"sha256"}:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    return "Unknown action. Use: stats, upper, lower, title, strip, slugify, dedupe_lines, extract_urls, extract_emails, base64_encode, base64_decode, sha256."


TOOL = {
    "name": "text_tools",
    "description": "Text utilities: stats, case conversion, slugify, dedupe lines, extract URLs/emails, base64, sha256.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "stats|upper|lower|title|strip|slugify|dedupe_lines|extract_urls|extract_emails|base64_encode|base64_decode|sha256"},
            "text": {"type": "STRING", "description": "Input text"},
        },
        "required": ["action", "text"],
    },
    "handler": text_tools,
}
