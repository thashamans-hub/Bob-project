"""
Bob Mission Status plugin.
Gives a quick Bob/ECHO-7 flavored status report (time, identity, readiness).
"""
from __future__ import annotations

from datetime import datetime

PLUGIN = {
    "name": "bob_mission_status",
    "description": (
        "Get a quick Bob/ECHO-7 mission status report with current time and readiness message. "
        "Use when user asks for Bob status, mission status, or a quick readiness check."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "detail": {
                "type": "STRING",
                "description": "Optional: 'short' or 'full' (default short).",
            }
        },
    },
}


def run(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    detail = str(params.get("detail") or "short").strip().lower()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if detail == "full":
        return (
            f"BOB // ECHO-7 MISSION STATUS\n"
            f"Time: {now}\n"
            f"Identity: Bob (BoBrishio Morkl), legacy JARVIS\n"
            f"Core: ECHO-7 online\n"
            f"Readiness: Systems nominal. Ready for your command."
        )
    return f"BOB // ECHO-7 online at {now}. Systems nominal. Ready for your command."
