from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
NOTES_DIR = BASE_DIR / "memory" / "quick_notes"
NOTES_FILE = NOTES_DIR / "notes.json"


def _ensure():
    NOTES_DIR.mkdir(parents=True, exist_ok=True)
    if not NOTES_FILE.exists():
        NOTES_FILE.write_text("[]", encoding="utf-8")


def _load() -> list[dict[str, Any]]:
    _ensure()
    try:
        data = json.loads(NOTES_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _save(notes: list[dict[str, Any]]):
    _ensure()
    NOTES_FILE.write_text(json.dumps(notes, ensure_ascii=False, indent=2), encoding="utf-8")


def quick_note(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "add").strip().lower()
    text = str(params.get("text") or params.get("note") or params.get("content") or "").strip()
    tag = str(params.get("tag") or "").strip()
    limit = int(params.get("limit") or 10)

    notes = _load()

    if action in {"add", "create", "new"}:
        if not text:
            return "Missing note text."
        item = {
            "id": datetime.now().strftime("%Y%m%d%H%M%S%f"),
            "ts": datetime.now().isoformat(timespec="seconds"),
            "tag": tag,
            "text": text,
        }
        notes.append(item)
        _save(notes)
        return f"Note saved ({item['ts']})" + (f" [#{tag}]" if tag else "") + "."

    if action in {"list", "recent", "show"}:
        if not notes:
            return "No quick notes yet."
        filt = [n for n in notes if (not tag or str(n.get("tag","")).lower() == tag.lower())]
        tail = filt[-max(1, min(limit, 50)):]
        lines = ["Quick notes:"]
        for n in reversed(tail):
            t = n.get("ts","")
            tg = f" [#{n.get('tag')}]" if n.get("tag") else ""
            lines.append(f"- {t}{tg}: {n.get('text','')}")
        return "\n".join(lines)

    if action in {"search", "find"}:
        q = text.lower()
        if not q:
            return "Missing search text."
        hits = [n for n in notes if q in str(n.get("text","")).lower() or q in str(n.get("tag","")).lower()]
        if not hits:
            return "No matching notes."
        lines = ["Matching notes:"]
        for n in reversed(hits[-20:]):
            tg = f" [#{n.get('tag')}]" if n.get("tag") else ""
            lines.append(f"- {n.get('ts','')}{tg}: {n.get('text','')}")
        return "\n".join(lines)

    if action in {"clear"}:
        _save([])
        return "All quick notes cleared."

    return "Unknown action. Use: add, list, search, clear."


TOOL = {
    "name": "quick_note",
    "description": "Save and retrieve quick notes in Bob memory. Actions: add, list, search, clear.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "add | list | search | clear"},
            "text": {"type": "STRING", "description": "Note text or search query"},
            "tag": {"type": "STRING", "description": "Optional tag"},
            "limit": {"type": "INTEGER", "description": "Max notes for list (default 10)"},
        },
        "required": ["action"],
    },
    "handler": quick_note,
}
