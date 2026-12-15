"""
Bob Security Check plugin - safe local config sanity checks (no secrets printed).
"""
from __future__ import annotations

from pathlib import Path
import json

PLUGIN = {
    "name": "bob_security_check",
    "description": "Safe Bob/ECHO-7 local config sanity check. Reports only boolean/status, never secret values.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    base = Path(__file__).resolve().parent.parent
    cfg = base / "config" / "api_keys.json"
    lines = ["BOB // ECHO-7 SECURITY CHECK"]
    lines.append(f"Config exists: {cfg.exists()}")
    if cfg.exists():
        try:
            data = json.loads(cfg.read_text(encoding="utf-8", errors="ignore") or "{}")
            keys = ["gemini_api_key", "home_assistant_url", "home_assistant_token", "google_home_webhook_url"]
            for k in keys:
                v = data.get(k)
                configured = bool(v) and str(v).strip() not in {"", "YOUR_KEY_HERE", "http://homeassistant.local:8123"}
                lines.append(f"{k}: {'configured' if configured else 'not configured'}")
        except Exception as e:
            lines.append(f"Config parse error: {e}")
    lines.append("Note: No secret values are displayed.")
    return "\n".join(lines)
