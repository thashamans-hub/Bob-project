from __future__ import annotations

try:
    import psutil
except Exception:
    psutil = None


def battery_status(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    if psutil is None or not hasattr(psutil, "sensors_battery"):
        return "Battery status unavailable (psutil missing or unsupported)."
    try:
        b = psutil.sensors_battery()
        if b is None:
            return "No battery detected (desktop or unavailable)."
        pct = round(b.percent, 1)
        plugged = "plugged in" if b.power_plugged else "on battery"
        secs = b.secsleft
        left = ""
        if secs is not None and secs >= 0:
            h = int(secs // 3600)
            m = int((secs % 3600) // 60)
            left = f", ~{h}h {m}m left"
        return f"Battery: {pct}% ({plugged}{left})."
    except Exception as e:
        return f"Battery status failed: {e}"


TOOL = {
    "name": "battery_status",
    "description": "Get battery percentage, charging state, and estimated time left.",
    "parameters": {"type": "OBJECT", "properties": {}},
    "handler": battery_status,
}
