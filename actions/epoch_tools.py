from __future__ import annotations

from datetime import datetime, timezone


def epoch_tools(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "now").strip().lower()

    try:
        if action == "now":
            now = datetime.now(timezone.utc)
            return f"UTC now: {now.isoformat()} | epoch_seconds={int(now.timestamp())} | epoch_ms={int(now.timestamp()*1000)}"
        if action in {"to_iso", "from_epoch"}:
            val = params.get("value")
            if val is None:
                return "Missing value."
            v = float(val)
            # heuristic: ms if large
            if v > 1_000_000_000_000:
                dt = datetime.fromtimestamp(v / 1000, tz=timezone.utc)
            else:
                dt = datetime.fromtimestamp(v, tz=timezone.utc)
            return dt.isoformat()
        if action in {"to_epoch", "from_iso"}:
            s = str(params.get("value") or params.get("iso") or "").strip()
            if not s:
                return "Missing ISO datetime value."
            dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return str(int(dt.timestamp()))
        return "Unknown action. Use: now, to_iso, to_epoch."
    except Exception as e:
        return f"epoch_tools error: {e}"


TOOL = {
    "name": "epoch_tools",
    "description": "Convert between Unix epoch and ISO datetime, or get current UTC epoch.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "now|to_iso|to_epoch"},
            "value": {"type": "STRING", "description": "Epoch or ISO value depending on action"},
        },
        "required": ["action"],
    },
    "handler": epoch_tools,
}
