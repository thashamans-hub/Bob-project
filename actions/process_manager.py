from __future__ import annotations

try:
    import psutil
except Exception:
    psutil = None


def process_manager(parameters: dict | None = None, **kwargs) -> str:
    params = parameters if isinstance(parameters, dict) else {}
    if not params and kwargs:
        params = dict(kwargs)
    action = str(params.get("action") or "top_cpu").strip().lower()
    limit = int(params.get("limit") or 8)
    limit = max(1, min(limit, 20))

    if psutil is None:
        return "psutil is not available."

    try:
        if action in {"top_cpu", "cpu"}:
            procs = []
            for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
                try:
                    info = p.info
                    procs.append(info)
                except Exception:
                    pass
            procs.sort(key=lambda x: float(x.get("cpu_percent") or 0), reverse=True)
            lines = ["Top CPU processes:"]
            for p in procs[:limit]:
                lines.append(f"- {p.get('name','?')} (pid {p.get('pid')}) CPU {float(p.get('cpu_percent') or 0):.1f}% MEM {float(p.get('memory_percent') or 0):.1f}%")
            return "\n".join(lines)

        if action in {"top_mem", "memory", "ram"}:
            procs = []
            for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
                try:
                    procs.append(p.info)
                except Exception:
                    pass
            procs.sort(key=lambda x: float(x.get("memory_percent") or 0), reverse=True)
            lines = ["Top memory processes:"]
            for p in procs[:limit]:
                lines.append(f"- {p.get('name','?')} (pid {p.get('pid')}) MEM {float(p.get('memory_percent') or 0):.1f}% CPU {float(p.get('cpu_percent') or 0):.1f}%")
            return "\n".join(lines)

        if action in {"count"}:
            return f"Running processes: {len(psutil.pids())}"

        return "Unknown action. Use: top_cpu, top_mem, count."
    except Exception as e:
        return f"Process manager failed: {e}"


TOOL = {
    "name": "process_manager",
    "description": "Read-only process info: top CPU/memory processes and process count.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "top_cpu|top_mem|count"},
            "limit": {"type": "INTEGER", "description": "Max processes to list (default 8)"},
        },
        "required": ["action"],
    },
    "handler": process_manager,
}
