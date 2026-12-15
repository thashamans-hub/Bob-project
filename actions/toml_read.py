from __future__ import annotations

from pathlib import Path
import json

try:
    import tomllib
except Exception:
    tomllib = None


def toml_read(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    path = str(params.get("path") or "").strip()
    if not path:
        return "Missing path."
    if tomllib is None:
        return "tomllib not available on this Python."
    p = Path(path).expanduser().resolve()
    if not p.exists() or not p.is_file():
        return f"File not found: {p}"
    try:
        data = tomllib.loads(p.read_text(encoding="utf-8", errors="replace"))
        return json.dumps(data, ensure_ascii=False, indent=2)[:8000]
    except Exception as e:
        return f"toml_read error: {e}"


TOOL = {
    "name": "toml_read",
    "description": "Read and parse a TOML file into JSON (read-only, limited output).",
    "parameters": {
        "type": "OBJECT",
        "properties": {"path": {"type": "STRING", "description": "Path to .toml file"}},
        "required": ["path"],
    },
    "handler": toml_read,
}
