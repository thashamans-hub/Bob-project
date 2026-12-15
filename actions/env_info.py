from __future__ import annotations

import os
import platform
import sys


def env_info(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "summary").strip().lower()

    if action in {"summary", "status"}:
        return (
            f"OS: {platform.system()} {platform.release()} ({platform.version()})\n"
            f"Machine: {platform.machine()}\n"
            f"Python: {sys.version.split()[0]}\n"
            f"User: {os.getenv('USERNAME') or os.getenv('USER') or 'unknown'}\n"
            f"CWD: {os.getcwd()}"
        )
    if action == "python":
        return sys.version
    if action == "platform":
        return platform.platform()
    return "Unknown action. Use: summary, python, platform."


TOOL = {
    "name": "env_info",
    "description": "Get safe environment info: OS, Python version, machine, user, cwd.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "summary|python|platform"},
        },
    },
    "handler": env_info,
}
