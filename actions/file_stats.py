from __future__ import annotations

from pathlib import Path
from collections import Counter


def file_stats(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    path = str(params.get("path") or "").strip()
    if not path:
        return "Missing path."
    p = Path(path).expanduser().resolve()
    if not p.exists() or not p.is_file():
        return f"File not found: {p}"
    try:
        data = p.read_text(encoding="utf-8", errors="replace")
        lines = data.splitlines()
        words = [w for w in data.replace("\n", " ").split(" ") if w.strip()]
        chars = len(data)
        ext = p.suffix.lower() or "(none)"
        common = Counter([w.strip(".,;:!?()[]{}\"'").lower() for w in words if w.strip()]).most_common(5)
        common_s = ", ".join(f"{w}:{c}" for w, c in common) if common else "n/a"
        return (
            f"File: {p.name}\n"
            f"Size: {p.stat().st_size} bytes\n"
            f"Lines: {len(lines)}\n"
            f"Words: {len(words)}\n"
            f"Chars: {chars}\n"
            f"Ext: {ext}\n"
            f"Top words: {common_s}"
        )
    except Exception as e:
        return f"file_stats error: {e}"


TOOL = {
    "name": "file_stats",
    "description": "Read-only file statistics: size, lines, words, chars, top words.",
    "parameters": {
        "type": "OBJECT",
        "properties": {"path": {"type": "STRING", "description": "Path to text file"}},
        "required": ["path"],
    },
    "handler": file_stats,
}
