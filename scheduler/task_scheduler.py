import asyncio
import logging
from datetime import datetime
from typing import Optional, Any, Dict, Union
from threading import Thread
import sys

# Assuming TaskConfig and logger are imported from other modules or defined globally in this file context.
# If they are local imports:
# from .config import TaskConfig
# from ..utils import logger

logger = logging.getLogger(__name__)

class TaskScheduler:
    def __init__(self):
        self.task_callbacks: Dict[str, Dict[str, Any]] = {}
        self.running_tasks: Dict[str, asyncio.Task] = {}
        self.active_scheduler_handle: Optional[Any] = None

    async def _execute_task(self, name: str, interval_seconds: float) -> None:
        """Execute a task, handling both sync and async callbacks."""
        if name not in self.task_callbacks:
            return

        callback = self.task_callbacks[name]['callback']
        
        if asyncio.iscoroutine(callback):
            await callback()
        else:
            # Run sync tasks in executor to avoid blocking
            try:
                loop = asyncio.get_running_loop()
                await loop.run_in_executor(None, callback)
            except RuntimeError as e:
                if "no running event loop" in str(e):
                    logger.warning("No event loop found when trying to run task %s. Attempting fallback.", name)
                    try:
                        callback()
                    except Exception as sync_exc:
                        logger.exception(f"Failed to execute sync callback for {name}: {sync_exc}")
                else:
                    raise
                    
        self.task_callbacks[name]['last_run'] = datetime.now()

    async def start(self, interval_seconds: float = 1.0) -> None:
        """Start the scheduler's periodic loop."""
        if self.active_scheduler_handle is not None:
            logger.warning("Scheduler already started.")
            return

        async def periodic_loop():
            while True:
                try:
                    # Wait for the interval before executing tasks
                    await asyncio.sleep(interval_seconds)
                    
                    # Execute all registered callbacks
                    active_tasks = [name for name in list(self.task_callbacks.keys())]
                    if active_tasks:
                        await asyncio.gather(*[self._execute_task(name, 0) for name in active_tasks], return_exceptions=True)
                        
                except asyncio.CancelledError:
                    break
                except Exception as e:
                    logger.exception(f"Scheduler periodic loop crashed: {e}")

        self.active_scheduler_handle = asyncio.create_task(periodic_loop())
        logger.info("TaskScheduler started.")

    def schedule(self, name: str, callback: Any, interval_seconds: float = 1.0) -> None:
        """Register a task with the scheduler."""
        if not isinstance(name, str):
            raise ValueError("Task name must be a string.")
        
        self.task_callbacks[name] = {
            'callback': callback,
            'last_run': datetime.now(),
            'interval': interval_seconds
        }

    def get_run_count(self, name: str) -> Optional[int]:
        """Helper to track how many times a task has run (implementation depends on storage)."""
        # Placeholder; implement persistence if required using memory or DB.
        return None

    async def stop(self) -> None:
        """Stop the scheduler gracefully."""
        logger.info("Stopping TaskScheduler.")
        
        if self.active_scheduler_handle is not None:
            self.active_scheduler_handle.cancel()
            try:
                await asyncio.gather(self.active_scheduler_handle, return_exceptions=True)
            except Exception as e:
                # Suppress cancellation errors during stop
                pass
            finally:
                self.active_scheduler_handle = None
                
        # Cancel all running task coroutines if they are long-running loops
        for name, task in list(self.running_tasks.items()):
            if not task.done():
                task.cancel()
            
        await asyncio.gather(*[t for t in self.running_tasks.values()], return_exceptions=True)
        
        self.task_callbacks.clear()
        self.running_tasks.clear()
        logger.info("TaskScheduler stopped.")

    def run_once(self, name: str) -> None:
        """Run a scheduled task once immediately without waiting for the interval."""
        if name in self.task_callbacks:
            asyncio.run_coroutine_threadsafe(
                self._execute_task(name, 0), 
                asyncio.get_event_loop()
            )
        else:
            logger.warning(f"Task {name} not found to run once.")

    def __del__(self):
        # Ensure cleanup if object is garbage collected while running
        try:
            if hasattr(self, 'active_scheduler_handle') and self.active_scheduler_handle is not None:
                asyncio.get_event_loop().call_soon_threadsafe(self.stop)
        except Exception:
            pass
