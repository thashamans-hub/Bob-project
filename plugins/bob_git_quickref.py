"""
Bob Git Quickref plugin.
"""
from __future__ import annotations

PLUGIN = {
    "name": "bob_git_quickref",
    "description": "Quick Git command reference for Bob/ECHO-7 workflows.",
    "parameters": {"type": "OBJECT", "properties": {}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    return """BOB // ECHO-7 GIT QUICKREF
- Status: git status -sb
- Diff: git diff --stat; git diff
- Stage: git add <file> / git add -A
- Commit: git commit -m "msg"
- Branch: git branch --show-current; git switch -c <name>
- Log: git log --oneline -n 10
- Safety: never revert user changes you didn't make; check git status first."""
