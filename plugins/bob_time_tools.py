"""
Bob Time Tools plugin.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_time_tools",
    "description": "Quick guide to Bob's time/date actions.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return """BOB // ECHO-7 TIME TOOLS
- Now: timestamp_now, time_now_iso (local/UTC)
- Plan: date_add, reminder, scheduler/automation tools
- Format: duration_format, time conversions
- Tip: for automations, prefer explicit timezone when needed."""
