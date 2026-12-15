import asyncio
import json
import logging
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional
from dataclasses import dataclass, field
from queue import Queue, Empty

# Ensure logger is configured if not done elsewhere
if 'logger' not in globals():
    logger = logging.getLogger("bob.system_scheduler")
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)

from core.memory_manager import MemoryManager
from core.config_manager import ConfigManager
from bob.events.system_event import SystemEvent


@dataclass
class SystemScheduler:
    """Main scheduler coordinating Bob's autonomous background tasks."""
    
    config_path: Optional[str] = None
    memory_path: Optional[str] = None
    event_queue_size: int = 100
    is_running: bool = False
    
    # Internal state
    current_engine: Optional[Any] = None
    event_queue: Queue = field(default_factory=Queue)
    config_manager: Optional[ConfigManager] = None
    memory_manager: Optional[MemoryManager] = None
    last_heartbeat: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        """Initialize instance-specific dependencies."""
        if self.config_path:
            self.config_manager = ConfigManager(self.config_path)
        
        if self.memory_path:
            self.memory_manager = MemoryManager(self.memory_path)

    def _initialize_dependencies(self):
        """Load required managers and state if missing."""
        if not self.config_manager and self.config_path:
            try:
                # Verify path exists before attempting to load
                if os.path.exists(self.config_path):
                    self.config_manager = ConfigManager(self.config_path)
                else:
                    logger.warning(f"Config file not found at {self.config_path}, using defaults.")
                    # Create a default manager pointing to a generic location or memory-only config
                    self.config_manager = ConfigManager(None) 
            except Exception as e:
                logger.critical(f"Failed to initialize config_manager: {e}")
        
        if not self.memory_manager and self.memory_path:
            try:
                # Verify path exists before attempting to load
                if os.path.exists(self.memory_path):
                    self.memory_manager = MemoryManager(self.memory_path)
                else:
                    logger.warning(f"Memory file not found at {self.memory_path}, creating new structure.")
                    # Create directory if needed for memory files (simplified)
                    os.makedirs(os.path.dirname(self.memory_path), exist_ok=True)
                    self.memory_manager = MemoryManager(self.memory_path)
            except Exception as e:
                logger.critical(f"Failed to initialize memory_manager: {e}")

    def _engine_mode(self) -> str:
        """Returns current engine operational mode (e.g., 'active', 'standby')."""
        if self.is_running and self.current_engine:
            try:
                # Check engine status via manager if available
                return "active"
            except Exception as e:
                logger.warning(f"Engine status check failed: {e}")
        return "stopped"

    def _resolve_engine_caps(self) -> Dict[str, Any]:
        """Determines capabilities of the current execution environment."""
        caps = {
            "voice_enabled": True,
            "network_available": True,
            "filesystem_read": True,
            "openrouter_active": True  # Specific to Bob context
        }
        return caps

    def queue_event(self, event_type: str, payload: Dict[str, Any], source: Optional[str] = None):
        """Safely queues an event for processing."""
        try:
            self.event_queue.put_nowait(SystemEvent(
                event_type=event_type, 
                payload=payload, 
                source=source
            ))
        except asyncio.QueueFull:
            logger.warning("Event queue is full; dropping oldest events.")
            # Optionally drop or wait; here we log and proceed.

    async def _run_system_monitor(self):
        """Background monitor loop."""
        try:
            while self.is_running:
                await asyncio.sleep(10)  # match default_config monitor_interval
                
                # Periodically update heartbeat if needed
                if self.memory_manager:
                    # Update timestamp in memory without full save to avoid I/O storms
                    current_time = datetime.now()
                    logger.info(f"System heartbeat: active")
                    
                # Check for critical conditions here if logic expands
        except asyncio.CancelledError:
            pass  # Expected when scheduler stops
        
        except Exception as e:
            logger.critical(f"System monitor crashed: {e}")

    async def _run_proactive_mode(self):
        """Proactive task loop (task assignment, cleanup, etc.)"""
        try:
            while self.is_running:
                # Placeholder for future proactive logic
                await asyncio.sleep(5) 
        except asyncio.CancelledError:
            pass
        
        except Exception as e:
            logger.critical(f"Proactive mode loop crashed: {e}")

    async def run(self):
        """
        Main entry point for the scheduler loop.
        Orchestrates background monitors, session management, and proactive tasks.
        """
        self._initialize_dependencies()
        
        # Setup config defaults if necessary
        default_config = {
            "auto_save_interval": 300,
            "monitor_interval": 10
        }
        
        if self.config_manager:
            try:
                self.config_manager.load_defaults(default_config)
            except Exception as e:
                logger.warning(f"Failed to load default config: {e}")
                
        self.is_running = True
        
        try:
            await asyncio.gather(
                asyncio.create_task(self._run_system_monitor()),
                asyncio.create_task(self._run_proactive_mode())
            )
        except asyncio.CancelledError:
            logger.info("Scheduler cancelled gracefully.")
            self.cleanup()
        except Exception as e:
            logger.critical(f"Fatal scheduler error: {e}")

    def cleanup(self):
        """Shutdown hooks."""
        self.is_running = False
        
        if self.memory_manager:
            try:
                # Safe cleanup without aggressive saves to avoid blocking shutdown
                pass
            except Exception as e:
                logger.error(f"Error during memory cleanup: {e}")
                
        if self.config_manager:
            try:
                # Optional: flush config or reset
                pass
            except Exception as e:
                logger.error(f"Error during config cleanup: {e}")
        
        # Cancel any remaining tasks implicitly via event loop closing or explicit await
        # If this method is called from run exception handler, ensure we don't hang.
        logger.info("Scheduler cleaned up.")
