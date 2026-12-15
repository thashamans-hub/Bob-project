from __future__ import annotations

from pathlib import Path


def file_basename(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    path = str(params.get("path") or params.get("file") or "").strip()
    if not path:
        return "Missing path."
    return Path(path).name


TOOL = {
    "name": "file_basename",
    "description": "Get basename from a file path.",
    "parameters": {"type": "OBJECT", "properties": {"path": {"type": "STRING"}}, "required": ["path"]},
    "handler": file_basename,
}
