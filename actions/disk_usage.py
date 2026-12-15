from __future__ import annotations

from pathlib import Path

try:
    import psutil
except Exception:
    psutil = None


def disk_usage(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    path = str(params.get("path") or params.get("drive") or "C:\\").strip()
    if psutil is None:
        return "psutil not available."
    try:
        p = Path(path)
        # psutil.disk_usage needs a path that exists; on Windows drive root is fine
        use = psutil.disk_usage(str(p))
        total = use.total / (1024**3)
        used = use.used / (1024**3)
        free = use.free / (1024**3)
        pct = use.percent
        return f"Disk {path}: {used:.1f} GB used / {total:.1f} GB total ({pct:.1f}%), {free:.1f} GB free."
    except Exception as e:
        return f"Disk usage failed: {e}"


TOOL = {
    "name": "disk_usage",
    "description": "Get disk usage for a path/drive (total, used, free, percent).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "path": {"type": "STRING", "description": "Drive or path, e.g. C:\\"},
        },
    },
    "handler": disk_usage,
}
