"""
Bob Focus Mode plugin.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_focus_mode",
    "description": "Suggest a focused Bob/ECHO-7 work mode: minimal distractions, clear next actions.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return """BOB // ECHO-7 FOCUS MODE
1. Pick one target outcome.
2. Silence non-essential notifications/monitors.
3. Use quick actions: quick_note, reminder, timestamp_now, word_count.
4. If Bob asks a question and you don't answer in 10s, he continues in background.
5. Close with: bob_system_quickcheck or bob_diagnostics."""