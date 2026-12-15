"""
Bob Release Checklist plugin.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_release_checklist",
    "description": "Release checklist for Bob/ECHO-7 updates.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return """BOB // ECHO-7 RELEASE CHECKLIST
- [ ] ast.parse changed files
- [ ] smoke new actions/plugins
- [ ] sec29 regression pass
- [ ] startup smoke (no traceback)
- [ ] README.md + requirements.txt updated
- [ ] sync to E:\\apps\\Bob
- [ ] update desktop zip (no secrets/logs/cache)
- [ ] publish static site (Netlify auth/site link for fixed URL)"""