from __future__ import annotations

from pathlib import Path


def bob_status_report(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    base = Path(__file__).resolve().parent.parent
    actions = [p for p in (base / "actions").glob("*.py") if p.name != "__init__.py" and not p.name.startswith("_")]
    plugins = [p for p in (base / "plugins").glob("*.py") if p.name != "__init__.py" and not p.name.startswith("_")]
    checks = {
        "README": (base / "readme.md").exists(),
        "requirements": (base / "requirements.txt").exists(),
        "site": (base / "site" / "index.html").exists(),
        "map": (base / "dashboard" / "static" / "world_map.html").exists(),
        "ui": (base / "ui.py").exists(),
        "main": (base / "main.py").exists(),
    }
    ok = sum(checks.values())
    lines = [
        "BOB // ECHO-7 STATUS REPORT",
        f"Actions (files): {len(actions)}",
        f"Plugins (files): {len(plugins)}",
        f"Readiness: {ok}/{len(checks)}",
    ]
    for k, v in checks.items():
        lines.append(f"- {k}: {'OK' if v else 'MISSING'}")
    return "\n".join(lines)


TOOL = {
    "name": "bob_status_report",
    "description": "Report Bob/ECHO-7 action/plugin counts and key file readiness.",
    "parameters": {"type": "OBJECT", "properties": {}},
    "handler": bob_status_report,
}
