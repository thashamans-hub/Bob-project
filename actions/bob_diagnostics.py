from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from memory.config_manager import load_api_keys, get_gemini_key

BASE_DIR = Path(__file__).resolve().parent.parent


def _safe_exists(*parts: str) -> bool:
    try:
        return (BASE_DIR.joinpath(*parts)).exists()
    except Exception:
        return False


def bob_diagnostics(parameters: dict | None = None, **kwargs) -> str:
    """Return a compact Bob/mission diagnostics report (no secrets)."""
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)

    report: dict[str, Any] = {}

    # Identity
    try:
        from bob.personality import PERSONA, identity_card
        report["identity"] = {
            "name": PERSONA.get("name"),
            "legacy_name": PERSONA.get("legacy_name"),
            "designation": PERSONA.get("designation"),
            "build": PERSONA.get("build"),
        }
    except Exception:
        report["identity"] = {"name": "Bob"}

    # Config / integrations (no secrets)
    try:
        cfg = load_api_keys() or {}
        report["config"] = {
            "gemini_key_configured": bool(get_gemini_key()),
            "home_assistant_configured": bool(str(cfg.get("home_assistant_url") or "").strip() and str(cfg.get("home_assistant_token") or "").strip()),
            "google_home_webhook_configured": bool(str(cfg.get("google_home_webhook_url") or "").strip()),
            "dashboard_https": bool(cfg.get("dashboard_https")),
            "dashboard_port": cfg.get("dashboard_port", 8000),
            "input_device": cfg.get("input_device", ""),
            "output_device": cfg.get("output_device", ""),
        }
    except Exception as e:
        report["config_error"] = str(e)

    # Provider / runtime mode
    try:
        from memory.config_manager import get_provider_mode, get_pipeline
        report["provider"] = {
            "mode": get_provider_mode(),
            "pipeline": get_pipeline(),
        }
    except Exception as e:
        report["provider_error"] = str(e)

    # Dashboard / cache
    try:
        _cfg = load_api_keys() or {}
        port = int(_cfg.get("dashboard_port", 8000) or 8000)
        report["dashboard"] = {"url": f"http://127.0.0.1:{port}/static/world_map.html", "port": port}
    except Exception:
        pass
    try:
        from actions.web_search import _WEB_SEARCH_CACHE
        report["web_search_cache_entries"] = len(_WEB_SEARCH_CACHE)
    except Exception:
        pass

    # Files / subsystems
    def _count_py(dir_name: str) -> int:
        try:
            d = BASE_DIR / dir_name
            return sum(1 for p in d.glob("*.py") if not p.name.startswith("__") and not p.name.endswith(".disabled"))
        except Exception:
            return -1

    wallpaper = any(_safe_exists("assets", f"bob_background{e}") for e in (".png", ".jpg", ".jpeg", ".webp"))
    report["subsystems"] = {
        "map_html": _safe_exists("dashboard", "static", "world_map.html"),
        "dashboard_server": _safe_exists("dashboard", "server.py"),
        "google_home_action": _safe_exists("actions", "google_home.py"),
        "web_search_action": _safe_exists("actions", "web_search.py"),
        "map_controller_action": _safe_exists("actions", "map_controller.py"),
        "wallpaper": wallpaper,
        "action_files": _count_py("actions"),
        "plugin_files": _count_py("plugins"),
    }

    # Runtime hints
    report["runtime"] = {
        "cwd": os.getcwd(),
        "platform": os.name,
    }

    fmt = str(params.get("format") or "text").strip().lower()
    if fmt == "json":
        return json.dumps(report, ensure_ascii=False, indent=2)

    lines = []
    ident = report.get("identity", {})
    lines.append(f"Bob Diagnostics — {ident.get('name','Bob')} ({ident.get('designation','')}, build {ident.get('build','')})")
    cfg = report.get("config", {})
    lines.append(
        "Config: "
        f"gemini={'ok' if cfg.get('gemini_key_configured') else 'missing'}; "
        f"home_assistant={'ok' if cfg.get('home_assistant_configured') else 'not configured'}; "
        f"webhook={'ok' if cfg.get('google_home_webhook_configured') else 'not configured'}; "
        f"dashboard_port={cfg.get('dashboard_port',8000)}; "
        f"dashboard_https={'on' if cfg.get('dashboard_https') else 'off'}"
    )
    prov = report.get("provider", {})
    if prov:
        pipe = prov.get("pipeline") or {}
        lines.append(
            "Provider: "
            f"mode={prov.get('mode')}; "
            f"llm={pipe.get('llm')}; stt={pipe.get('stt')}; tts={pipe.get('tts')}"
        )
    lines.append(
        "Audio: "
        f"input={cfg.get('input_device') or 'default'}; "
        f"output={cfg.get('output_device') or 'default'}"
    )
    subs = report.get("subsystems", {})
    parts = []
    for k, v in subs.items():
        if isinstance(v, bool):
            parts.append(f"{k}={'ok' if v else 'missing'}")
        else:
            parts.append(f"{k}={v}")
    lines.append("Subsystems: " + ", ".join(parts))
    dash = report.get("dashboard", {})
    if dash:
        lines.append(f"Dashboard: {dash.get('url')} (port {dash.get('port')})")
    if "web_search_cache_entries" in report:
        lines.append(f"Web search cache: {report['web_search_cache_entries']} entries")
    lines.append("Note: No secrets included. Use google_home action=test for live HA/webhook test.")
    return "\n".join(lines)


TOOL = {
    "name": "bob_diagnostics",
    "description": "Return a compact Bob diagnostics/mission report: identity, config state, and subsystem health (no secrets).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "format": {
                "type": "STRING",
                "description": "text or json (default text)",
            }
        },
    },
    "handler": bob_diagnostics,
}
