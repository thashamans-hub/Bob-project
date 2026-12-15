from __future__ import annotations

from pathlib import Path


def file_extension(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    path = str(params.get("path") or params.get("file") or params.get("name") or "").strip()
    if not path:
        return "Missing path."
    suf = Path(path).suffix
    return suf if suf else "(no extension)"


TOOL = {
    "name": "file_extension",
    "description": "Get file extension from a path or filename.",
    "parameters": {"type": "OBJECT", "properties": {"path": {"type": "STRING"}}, "required": ["path"]},
    "handler": file_extension,
}
