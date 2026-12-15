"""
Bob Command Examples plugin.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_command_examples",
    "description": "Show practical Bob/ECHO-7 command examples by category.",
    "parameters": {"type": "OBJECT", "properties": {"category": {"type": "STRING", "description": "all|system|files|smart_home|dev"}}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    cat = str(params.get("category") or "all").lower()
    data = {
        "system": ["Bob status", "Show disk usage", "Top CPU processes", "Run diagnostics"],
        "files": ["Hash file ...", "Tail file ...", "CSV preview ...", "Read TOML/INI ..."],
        "smart_home": ["Turn on living room light", "Set brightness to 30%", "Activate scene movie night"],
        "dev": ["JSON get a.b.0", "Regex find ...", "Base64 encode ...", "Diff these two texts"],
    }
    if cat in data:
        return "BOB // ECHO-7 EXAMPLES\n- " + "\n- ".join(data[cat])
    lines = ["BOB // ECHO-7 EXAMPLES"]
    for k, v in data.items():
        lines.append(f"[{k}] " + "; ".join(v))
    return "\n".join(lines)
