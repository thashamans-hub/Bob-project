from __future__ import annotations

from pathlib import Path
import mimetypes


def path_info(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    path = str(params.get("path") or "").strip()
    if not path:
        return "Missing path."
    p = Path(path).expanduser()
    try:
        exists = p.exists()
        info = {
            "path": str(p),
            "exists": exists,
            "is_file": p.is_file() if exists else False,
            "is_dir": p.is_dir() if exists else False,
            "suffix": p.suffix.lower(),
            "name": p.name,
        }
        if exists and p.is_file():
            st = p.stat()
            info["size_bytes"] = st.st_size
            mt, _ = mimetypes.guess_type(str(p))
            info["mime"] = mt or "unknown"
        return "\n".join(f"{k}: {v}" for k, v in info.items())
    except Exception as e:
        return f"path_info error: {e}"


TOOL = {
    "name": "path_info",
    "description": "Get safe path info: exists, type, suffix, size, mime.",
    "parameters": {
        "type": "OBJECT",
        "properties": {"path": {"type": "STRING", "description": "File or directory path"}},
        "required": ["path"],
    },
    "handler": path_info,
}
