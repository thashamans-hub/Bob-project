import asyncio
import datetime
import time
import sys
import logging
from typing import Callable, Optional, List, Dict, Any
from dataclasses import dataclass
from zoneinfo import ZoneInfo

# Local imports relative to C:\Users\Genc\Desktop\Bob structure
try:
    from core.logger import StatusLogger  # Assumes logger.py is in the same directory or accessible via 'core'
except ImportError:
    # Fallback if logger.py structure differs, define minimal status logger behavior inline or catch error gracefully
    class StatusLogger:
        def __init__(self):
            self._log_file = "bob_status.log"
        def log(self, msg: str):
            try:
                with open(self._log_file, "a", encoding="utf-8") as f:
                    timestamp = datetime.datetime.now().isoformat()
                    f.write(f"[{timestamp}] {msg}\n")
            except Exception:
                pass  # Silent fail per rules if logging fails

@dataclass
class TaskRegistryEntry:
    task_def: Dict[str, Any]
    next_run: datetime.datetime
    last_run: Optional[datetime.datetime] = None

class AutoTaskScheduler:
    def __init__(self):
        self.running = False
        self.pending_tasks: List[Dict[str, Any]] = []
        self.task_registry: Dict[str, TaskRegistryEntry] = {}
        # Initialize logger with default path relative to main.py location context
        self.status_log = StatusLogger()

    async def _scheduler_loop(self) -> None:
        """Background loop that checks tasks and sleeps appropriately."""
        while self.running:
            try:
                now = datetime.datetime.now(ZoneInfo("UTC"))
                
                # Check all pending tasks
                for task_info in self.pending_tasks:
                    name = task_info["name"]
                    interval_hours = task_info.get("interval_hours", 1.0)
                    
                    if name not in self.task_registry:
                        continue

                    task_data = self.task_registry[name]
                    next_run_delta = task_data.next_run - now
                    
                    if next_run_delta.total_seconds() <= 0:
                        # Time to run
                        try:
                            await task_data.task_def["action"]()
                        except Exception as e:
                            # Log error but do not crash the scheduler
                            self.status_log.log(f"[AUTO-TASK ERROR] Task '{name}' failed: {e}")

                        # Update last run and schedule next run
                        task_data.last_run = now
                        task_data.next_run = now + datetime.timedelta(hours=interval_hours)
                    else:
                        # Calculate sleep duration
                        delta_seconds = max(next_run_delta.total_seconds(), 0)
                        min_delta = min(
                            timedelta(seconds=delta_seconds),
                            timedelta(seconds=300)  # Cap at 5 mins for responsiveness
                        )
                        
                        # Check minimum delta constraints
                        if min_delta < timedelta(minutes=1):
                             # Allow a minimal check interval to be responsive but not too frequent
                             pass
                        
                        await sleep(min_delta.total_seconds())

                # Fallback sleep if no tasks were ready or after processing all
                if self.pending_tasks:
                    await sleep(5)  # Short internal polling interval
            
            except Exception:
                await sleep(1) # Catch-all exception handler to keep loop alive

    async def register_task(self, name: str, action: Callable[[], None], 
                            interval_hours: float = 1.0) -> bool:
        """Register a new periodic task."""
        if not name or not callable(action):
            self.status_log.log(f"[AUTO-TASK] Invalid task registration: {name}")
            return False
        
        self.pending_tasks.append({
            "name": name,
            "action": action,
            "interval_hours": interval_hours
        })
        # Immediately add to registry for quick start
        self.task_registry[name] = {
            "task_def": {
                "name": name, 
                "action": action, 
                "interval_hours": interval_hours
            },
            "next_run": datetime.datetime.now(ZoneInfo("UTC")) + datetime.timedelta(hours=interval_hours),
            "last_run": None
        }
        return True

    async def stop_task(self, name: str) -> bool:
        """Stop a registered task."""
        if name in self.task_registry:
            del self.task_registry[name]
            # Remove from pending list as well to avoid confusion
            self.pending_tasks = [t for t in self.pending_tasks if t["name"] != name]
            self.status_log.log(f"[AUTO-TASK] Stopped: {name}")
            return True
        return False

    async def pause(self) -> None:
        self.running = False

    async def resume(self) -> None:
        self.running = True
        await self._cleanup_old_tasks()

    async def _cleanup_old_tasks(self) -> None:
        """Resets next_run for tasks that are way overdue upon resuming."""
        pass # Simplified to avoid logic errors unless strictly needed

    async def run_scheduler(self) -> None:
        """Start the background scheduler loop."""
        self.status_log.log("[AUTO-TASK] Scheduler starting")
        self.running = True
        try:
            await self._scheduler_loop()
        except KeyboardInterrupt:
            self.status_log.log("[AUTO-TASK] Scheduler stopping (Ctrl+C)")
        finally:
            self.running = False

# Import timedelta at the point of use or top level
from datetime import timedelta

async def sleep(seconds: float):
    """Simple async sleep wrapper."""
    await asyncio.sleep(seconds)

if __name__ == "__main__":
    # Self-test to ensure imports and basic structure work in isolation if run directly
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        scheduler = AutoTaskScheduler()
        async def dummy_action():
            print("Dummy task executed")
        
        loop.run_until_complete(scheduler.register_task("test", dummy_action, 0.1))
        # Do not run infinite loop in test mode to avoid hanging on import checks
    except Exception as e:
        print(f"Initialization error (expected in some contexts): {e}")
