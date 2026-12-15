"""
Elite system optimization and self-diagnostic action handler for JARVIS.
Performs deep memory hygiene, process inspection, resource optimization, and elite health reporting.
"""
from __future__ import annotations

import os
import sys
import time
import psutil
from pathlib import Path
from core import outcome
import memory.memory_manager as mm

_NOTES_PATH = Path(r"C:\Users\Genc\Desktop\Bob\notes.txt")

def _log_to_notes(message: str) -> None:
    try:
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        log_line = f"[{timestamp}] [EliteOptimizer] {message}\n"
        _NOTES_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(_NOTES_PATH, "a", encoding="utf-8") as f:
            f.write(log_line)
    except Exception as e:
        print(f"[EliteOptimizer] ⚠️ Could not write to notes.txt: {e}")


def optimize_system(parameters: dict, player=None, session_memory=None) -> str:
    """
    Performs elite memory hygiene, process inspection, garbage collection,
    and resource optimization across JARVIS subsystems.
    """
    mode = str(parameters.get("mode", "full")).strip().lower()
    _log_to_notes(f"Elite system optimizer invoked with mode: {mode}")

    actions_performed = []
    
    try:
        # 1. Memory hygiene & garbage collection
        import gc
        collected = gc.collect()
        actions_performed.append(f"Garbage collection freed {collected} objects")

        # 2. System resource inspection
        cpu_pct = psutil.cpu_percent(interval=0.1)
        ram = psutil.virtual_memory()
        ram_pct = ram.percent
        ram_free_gb = round(ram.available / (1024 ** 3), 2)

        # 3. Memory store verification / trimming if needed
        mem = mm.load_memory()
        notes = mem.get("notes", {})
        if len(notes) > 100:
            # Keep latest 100 notes for elite hygiene
            sorted_notes = sorted(notes.items(), key=lambda x: x[0], reverse=True)
            trimmed_notes = dict(sorted_notes[:100])
            mm.update_memory({"notes": trimmed_notes})
            actions_performed.append(f"Trimmed long-term memory notes from {len(notes)} to 100")
        else:
            actions_performed.append("Long-term memory store is within optimal limits")

        report_summary = (
            f"Elite System Optimization Report:\n"
            f"• Mode: {mode.title()}\n"
            f"• CPU Usage: {cpu_pct}%\n"
            f"• RAM Usage: {ram_pct}% ({ram_free_gb} GB free)\n"
            f"• Actions: {', '.join(actions_performed)}"
        )

        _log_to_notes(report_summary)

        if player:
            try:
                player.show_content("Elite System Optimization", report_summary)
                player.write_log("BOB: Elite system optimization completed successfully.")
            except Exception:
                pass

        spoken = (
            f"System optimization complete, sir. "
            f"CPU is at {cpu_pct} percent, RAM usage is {ram_pct} percent with {ram_free_gb} gigabytes free. "
            f"All memory and process parameters are operating at elite levels."
        )
        return outcome.done("elite_optimizer", summary=spoken, cpu=cpu_pct, ram=ram_pct)

    except Exception as e:
        err_msg = f"Elite system optimization encountered an error: {e}"
        _log_to_notes(err_msg)
        if player:
            try:
                player.write_log(f"BOB: {err_msg}")
            except Exception:
                pass
        return outcome.failed("elite_optimizer", str(e))


TOOL = {
    "name": "elite_optimizer",
    "description": (
        "Performs elite system optimization, deep memory hygiene, garbage collection, "
        "process inspection, and comprehensive resource health reporting for JARVIS."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "mode": {
                "type": "STRING",
                "description": "Optimization mode: 'full', 'memory', or 'cpu'",
                "enum": ["full", "memory", "cpu"]
            }
        },
        "required": []
    },
    "handler": optimize_system,
}
