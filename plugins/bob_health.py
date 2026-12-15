"""
Bob Health plugin - quick health/readiness report.
"""
from __future__ import annotations

try:
    import psutil
except Exception:
    psutil = None

PLUGIN = {
    "name": "bob_health",
    "description": "Quick Bob/ECHO-7 health report: CPU, RAM, disk, process count. Use for health check/status.",
    "parameters": {"type": "OBJECT", "properties": {"path": {"type": "STRING", "description": "Disk path, default C:\\"}}},
}


def run(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    path = str(params.get("path") or "C:\\")
    lines = ["BOB // ECHO-7 HEALTH"]
    if psutil is None:
        return "BOB // ECHO-7 HEALTH\npsutil unavailable."
    try:
        lines.append(f"CPU: {psutil.cpu_percent(interval=0.2):.1f}%")
        vm = psutil.virtual_memory()
        lines.append(f"RAM: {vm.percent:.1f}% ({vm.used/1024**3:.1f}/{vm.total/1024**3:.1f} GB)")
        du = psutil.disk_usage(path)
        lines.append(f"Disk {path}: {du.percent:.1f}% used")
        lines.append(f"Processes: {len(psutil.pids())}")
        lines.append("Status: NOMINAL")
        return "\n".join(lines)
    except Exception as e:
        return f"BOB // ECHO-7 HEALTH\nError: {e}"
