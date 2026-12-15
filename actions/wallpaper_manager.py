from __future__ import annotations

import shutil
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS = BASE_DIR / "assets"
EXTS = (".png", ".jpg", ".jpeg", ".webp")


def _find_wallpaper() -> Path | None:
    for ext in EXTS:
        p = ASSETS / f"bob_background{ext}"
        if p.exists():
            return p
    return None


def wallpaper_manager(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "status").strip().lower()
    path = str(params.get("path") or params.get("file") or "").strip()

    if action in {"status", "get"}:
        wp = _find_wallpaper()
        if wp:
            return f"Wallpaper active: {wp}"
        return "No wallpaper found in assets/bob_background.*"

    if action in {"set", "change"}:
        if not path:
            return "Missing path to image file."
        src = Path(path).expanduser().resolve()
        if not src.exists() or not src.is_file():
            return f"File not found: {src}"
        if src.suffix.lower() not in EXTS:
            return "Unsupported image type. Use png/jpg/jpeg/webp."
        ASSETS.mkdir(parents=True, exist_ok=True)
        # remove old wallpapers
        for ext in EXTS:
            old = ASSETS / f"bob_background{ext}"
            if old.exists():
                try:
                    old.unlink()
                except Exception:
                    pass
        dst = ASSETS / f"bob_background{src.suffix.lower()}"
        shutil.copy2(src, dst)
        return f"Wallpaper set to {dst}. Restart Bob or reload UI to apply fully."

    if action in {"reset", "clear"}:
        removed = []
        for ext in EXTS:
            old = ASSETS / f"bob_background{ext}"
            if old.exists():
                try:
                    old.unlink()
                    removed.append(old.name)
                except Exception:
                    pass
        return "Removed wallpaper files: " + (", ".join(removed) if removed else "none") + ". Restart Bob to apply."

    return "Unknown action. Use: status, set, reset."


TOOL = {
    "name": "wallpaper_manager",
    "description": "Manage Bob UI wallpaper background (assets/bob_background.*). Actions: status, set, reset.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "status|set|reset"},
            "path": {"type": "STRING", "description": "Image path for set"},
        },
        "required": ["action"],
    },
    "handler": wallpaper_manager,
}
