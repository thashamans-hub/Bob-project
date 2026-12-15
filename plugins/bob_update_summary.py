"""
Bob Update Summary plugin.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_update_summary",
    "description": "Summarize recent Bob/ECHO-7 capability areas and where to look.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return """BOB // ECHO-7 UPDATE SUMMARY
- Core: voice assistant, tools/actions, plugins, memory, diagnostics.
- Map: all Sweden free cameras (Trafikverket/LiveTrafik + WebcamCollections + custom), filters, export, copy link.
- Smart Home: Google Home/HA bridge via google_home action.
- Behavior: if Bob asks a question and no answer in 10s, he continues in background.
- Docs: README.md and requirements.txt kept current; desktop zip refreshed after major updates."""