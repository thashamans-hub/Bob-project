from datetime import datetime
import json
import logging
import threading
import asyncio
import os
from enum import Enum
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

# Paths from context
PROJECT_ROOT = r"C:\Users\Genc\Desktop\Bob"
LONG_TERM_MEMORY_FILE = os.path.join(PROJECT_ROOT, "memory", "long_term.json")

class SchedulerState(Enum):
    IDLE = "idle"
    RUNNING = "running"
    EXITING = "exiting"

class SystemScheduler:
    def __init__(self):
        self.state = SchedulerState.IDLE
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._event_loop: Optional[asyncio.AbstractEventLoop] = None
        self.user_satisfaction_level = "extremely low"  # From memory context
        self.long_term_memory_path = LONG_TERM_MEMORY_FILE
        
    async def run(self):
        """Main entry point to start the scheduler."""
        try:
            self.state = SchedulerState.RUNNING
            loop = asyncio.get_event_loop()
            self._event_loop = loop
            
            # Set up background monitoring
            monitor_task = asyncio.create_task(self._run_background_monitor())
            
            # Run proactive tasks periodically (simulated interval)
            proactive_task = asyncio.create_task(self._run_proactive_mode_periodic())
            
            # Wait for stop event or exception
            try:
                await asyncio.wait_for(self._stop_event.wait(), timeout=1.0)
            except asyncio.TimeoutError:
                pass
                
        except Exception as e:
            logger.error(f"Scheduler main run failed: {e}")
            
        finally:
            await self._cleanup()

    async def _run_background_monitor(self):
        """Monitor system status and logs for long-term context."""
        try:
            while not self._stop_event.is_set():
                # Simulated logic: check logs, verify project state
                # await self._check_project_health() 
                await asyncio.sleep(60)  # Check every minute
                
        except Exception as e:
            logger.error(f"Background monitor failed: {e}")

    async def _run_proactive_mode_periodic(self):
        """Execute proactive tasks like sending startup briefings or summarizing sessions."""
        try:
            while not self._stop_event.is_set():
                # Check if a session should be saved
                await self._save_session_summary()
                
                # Check for phone connection status (simulated)
                # await self._relay_phone_audio() 
                
                # Wait before next proactive check
                await asyncio.sleep(300)  # Every 5 minutes
                
        except Exception as e:
            logger.error(f"Proactive mode failed: {e}")

    async def _save_session_summary(self):
        """Save current session summary to memory."""
        try:
            # Construct summary based on recent interactions (simulated)
            summary = {
                "timestamp": datetime.now().isoformat(),
                "status": self.state.value,
                "satisfaction": self.user_satisfaction_level,
                "last_action": "scheduler_cycle"
            }
            
            # Load existing memory to merge
            try:
                with open(self.long_term_memory_path, 'r', encoding='utf-8') as f:
                    current_memory = json.load(f)
                # Merge strategy: update last known state
                if "notes" not in current_memory:
                    current_memory["notes"] = {}
                current_memory["notes"]["last_session_summary"] = summary
                
                with open(self.long_term_memory_path, 'w', encoding='utf-8') as f:
                    json.dump(current_memory, f, indent=2)
            except FileNotFoundError:
                # Initialize memory file if missing
                with open(self.long_term_memory_path, 'w', encoding='utf-8') as f:
                    json.dump({"notes": summary}, f, indent=2)
                    
        except Exception as e:
            logger.error(f"Failed to save session summary: {e}")

    def _cleanup(self):
        """Cleanup resources upon shutdown."""
        logger.info("Cleaning up system scheduler.")
        self.state = SchedulerState.EXITING
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=2.0)
        if self._event_loop:
            try:
                # Only close if we own the loop to avoid closing a running app's loop
                asyncio.get_event_loop().close() 
            except (RuntimeError, ValueError):
                pass

    def stop(self):
        """Request the scheduler to stop."""
        logger.info("Stopping system scheduler.")
        self._stop_event.set()
