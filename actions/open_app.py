from __future__ import annotations


def open_app(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    app_name = str(params.get("app_name") or params.get("name") or params.get("app") or "").strip()
    if not app_name:
        return "Missing app_name. Provide the full real application name."
    # Safety: do not auto-launch unknown apps from this stubbed action.
    return f"open_app is not fully configured in this build. Requested app: {app_name}. Use a configured app launcher/computer control action instead."


TOOL = {
    "name": "open_app",
    "description": "Stub: open a desktop app by real name (not fully configured).",
    "parameters": {
        "type": "OBJECT",
        "properties": {"app_name": {"type": "STRING", "description": "Full real app name"}},
        "required": ["app_name"],
    },
    "handler": open_app,
}
