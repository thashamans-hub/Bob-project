from __future__ import annotations

import re


def password_strength(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    pw = str(params.get("password") or params.get("text") or "")
    if not pw:
        return "Missing password."
    score = 0
    notes = []
    if len(pw) >= 8: score += 1
    else: notes.append("too short (<8)")
    if len(pw) >= 12: score += 1
    if re.search(r"[a-z]", pw) and re.search(r"[A-Z]", pw): score += 1
    else: notes.append("add mixed case")
    if re.search(r"\d", pw): score += 1
    else: notes.append("add digits")
    if re.search(r"[^A-Za-z0-9]", pw): score += 1
    else: notes.append("add symbols")
    label = ["very weak","weak","ok","good","strong","very strong"][min(score,5)]
    return f"Strength: {label} ({score}/5). " + ("Suggestions: " + ", ".join(notes) if notes else "Looks solid.")


TOOL = {
    "name": "password_strength",
    "description": "Check password strength and give simple suggestions (local only).",
    "parameters": {
        "type": "OBJECT",
        "properties": {"password": {"type": "STRING", "description": "Password to evaluate"}},
        "required": ["password"],
    },
    "handler": password_strength,
}
