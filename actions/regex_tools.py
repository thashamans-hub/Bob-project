from __future__ import annotations

import re


def regex_tools(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "find").strip().lower()
    pattern = str(params.get("pattern") or "")
    text = str(params.get("text") or "")
    repl = str(params.get("replacement") or "")
    flags_s = str(params.get("flags") or "").lower()
    flags = 0
    if "i" in flags_s:
        flags |= re.IGNORECASE
    if "m" in flags_s:
        flags |= re.MULTILINE
    if "s" in flags_s:
        flags |= re.DOTALL
    if not pattern:
        return "Missing pattern."
    try:
        if action in {"find", "search"}:
            m = re.search(pattern, text, flags)
            if not m:
                return "No match."
            return f"Match: {m.group(0)!r} at {m.span()}"
        if action in {"findall", "all"}:
            matches = re.findall(pattern, text, flags)
            return str(matches[:50])
        if action in {"replace", "sub"}:
            return re.sub(pattern, repl, text, count=0, flags=flags)
        return "Unknown action. Use: find, findall, replace."
    except Exception as e:
        return f"regex error: {e}"


TOOL = {
    "name": "regex_tools",
    "description": "Test regex patterns: find, findall, replace. Flags: i,m,s.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "find|findall|replace"},
            "pattern": {"type": "STRING", "description": "Regex pattern"},
            "text": {"type": "STRING", "description": "Input text"},
            "replacement": {"type": "STRING", "description": "Replacement for replace"},
            "flags": {"type": "STRING", "description": "i,m,s"},
        },
        "required": ["action", "pattern", "text"],
    },
    "handler": regex_tools,
}
