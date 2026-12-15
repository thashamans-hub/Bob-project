from __future__ import annotations

import subprocess
import sys


def _run_ps(script: str, timeout: int = 10) -> tuple[int, str, str]:
    try:
        # Force UTF-8 output from PowerShell to avoid locale decode crashes.
        full = "[Console]::OutputEncoding=[System.Text.Encoding]::UTF8; " + script
        p = subprocess.run(
            ["powershell", "-NoProfile", "-Command", full],
            capture_output=True, text=False, timeout=timeout,
        )
        out = (p.stdout or b"").decode("utf-8", errors="replace").strip()
        err = (p.stderr or b"").decode("utf-8", errors="replace").strip()
        return p.returncode, out, err
    except Exception as e:
        return 1, "", str(e)


def clipboard_manager(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "get").strip().lower()
    text = params.get("text")
    if text is None:
        text = params.get("content")

    if sys.platform != "win32":
        return "clipboard_manager currently supports Windows only."

    if action in {"get", "read"}:
        rc, out, err = _run_ps("Get-Clipboard -Raw")
        if rc != 0:
            return f"Clipboard read failed: {err or out}"
        return out if out else "(clipboard is empty)"

    if action in {"set", "write", "copy"}:
        if text is None:
            return "Missing 'text' for clipboard set."
        # Use Set-Clipboard with stdin via here-string-safe approach
        s = str(text)
        # Escape single quotes for PowerShell single-quoted string
        esc = s.replace("'", "''")
        rc, out, err = _run_ps(f"Set-Clipboard -Value '{esc}'")
        if rc != 0:
            return f"Clipboard write failed: {err or out}"
        return "Clipboard updated."

    if action in {"clear"}:
        rc, out, err = _run_ps("Set-Clipboard -Value $null")
        if rc != 0:
            return f"Clipboard clear failed: {err or out}"
        return "Clipboard cleared."

    return "Unknown action. Use: get, set, clear."


TOOL = {
    "name": "clipboard_manager",
    "description": "Read, write, or clear the Windows clipboard. Actions: get, set (text), clear.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "get | set | clear"},
            "text": {"type": "STRING", "description": "Text to copy when action=set"},
        },
        "required": ["action"],
    },
    "handler": clipboard_manager,
}
