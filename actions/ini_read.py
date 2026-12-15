from __future__ import annotations

from pathlib import Path
import configparser
import json


def ini_read(parameters: dict | None = None, **kwargs) -> str:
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
        cp = configparser.ConfigParser()
        cp.read(p, encoding="utf-8")
        data = {s: dict(cp.items(s)) for s in cp.sections()}
        if cp.defaults():
            data["DEFAULT"] = dict(cp.defaults())
        return json.dumps(data, ensure_ascii=False, indent=2)[:8000]
    except Exception as e:
        return f"ini_read error: {e}"


TOOL = {
    "name": "ini_read",
    "description": "Read and parse an INI/config file into JSON (read-only).",
    "parameters": {
        "type": "OBJECT",
        "properties": {"path": {"type": "STRING", "description": "Path to .ini/.cfg file"}},
        "required": ["path"],
    },
    "handler": ini_read,
}
