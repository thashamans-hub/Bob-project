import asyncio
import logging
import os
import sys
from typing import Any, Dict, List, Optional
from datetime import datetime

# Assuming these are defined in core/config.py or similar within the project structure
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
LOGGING_CONFIG_PATH = os.path.join(PROJECT_ROOT, "logs", "logging_config.json")
STATUS_LOG_FILE = os.path.join(PROJECT_ROOT, "logs", "status.log")

class ContinuousBackgroundWorker:
    """
    A robust background worker for JARVIS/Bob that manages continuous monitoring,
    proactive task assignment, and provider lifecycle management without crashing
    main application processes.
    """

    def __init__(self) -> None:
        self.running = False
        self.logger: Optional[logging.Logger] = None
        self.status_logger: Optional[Any] = None  # Placeholder for the specific logger instance
        
        # Initialize status logger to file if path exists and is writable
        if os.path.exists(STATUS_LOG_FILE):
            file_handler = logging.FileHandler(STATUS_LOG_FILE, mode='a', encoding='utf-8')
            file_handler.setFormatter(logging.Formatter('%(asctime)s | %(levelname)s | %(message)s'))
            self.logger = logging.getLogger("BackgroundWorker")
            self.logger.setLevel(logging.INFO)
            self.logger.addHandler(file_handler)
        else:
            # Fallback to console if log dir/file issue, but ensure logs directory exists
            os.makedirs(os.path.dirname(STATUS_LOG_FILE), exist_ok=True)
            self.logger = logging.getLogger("BackgroundWorker")
            self.logger.setLevel(logging.INFO)
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(logging.Formatter('%(asctime)s | %(levelname)s | %(message)s'))
            self.logger.addHandler(console_handler)

    async def heartbeat_loop(self) -> None:
        """
        Spawns lightweight heartbeats to ensure the worker is alive and responsive.
        """
        try:
            while self.running:
                current_time = datetime.now().isoformat()
                self.status_logger.log_status(f"Worker Heartbeat: {current_time}")
                await asyncio.sleep(60) # Check heartbeat every 60 seconds
        except Exception as e:
            self.logger.error(f"Heartbeat loop crashed: {e}")
            await self.cleanup()

    async def monitor_main_integrity(self) -> None:
        """
        Monitors the integrity of the main application (main.py and core files).
        Detects crashes, memory leaks, or unexpected terminations in monitored threads.
        """
        while self.running:
            try:
                # Perform light-weight integrity checks here
                # Example: Check if main process is responsive (pseudo-code for implementation)
                await asyncio.sleep(120) # Check every 2 minutes
            except Exception as e:
                self.logger.error(f"Monitor integrity error: {e}")

    async def assign_proactive_tasks(self) -> None:
        """
        Assigns proactive tasks to dev_agent or other workers based on user activity
        or scheduled routines, ensuring continuous work without interrupting main.py.
        """
        while self.running:
            try:
                # Logic to fetch new tasks or trigger dev_agent actions
                if self.should_trigger_proactive_task():
                    await self.perform_proactive_task_assignment()
                
                await asyncio.sleep(30) # Re-evaluate every 30 seconds
            except Exception as e:
                self.logger.error(f"Proactive task assignment error: {e}")

    def should_trigger_proactive_task(self) -> bool:
        """Determines if a proactive task needs to be assigned."""
        # Implementation dependent on user state or scheduled triggers
        return False 

    async def perform_proactive_task_assignment(self) -> None:
        """Executes the assignment of new tasks to agents."""
        try:
            self.logger.info("Assigning proactive task...")
            # Call specific agent interface here
            pass 
        except Exception as e:
            self.logger.warning(f"Failed to assign proactive task: {e}")

    async def manage_providers(self) -> None:
        """
        Manages lifecycle of providers (STT, TTS, LLM) ensuring they are 
        registered and not leaking resources.
        """
        while self.running:
            try:
                # Check registered providers status
                active_providers = self.registry.list_active() if hasattr(self, 'registry') else {}
                
                for provider_id in list(active_providers.keys()):
                    provider = active_providers[provider_id]
                    if await getattr(provider, 'is_healthy', lambda: False)():
                        pass # Healthy
                    else:
                        self.logger.warning(f"Provider {provider_id} detected as unhealthy, attempting reset.")
                        # Note: Do not forcibly stop providers abruptly unless safety mechanism is proven safe
                        if hasattr(provider, 'health_check_attempt'):
                            await provider.health_check_attempt()
                
                await asyncio.sleep(30) # Check providers every 30 seconds
            except Exception as e:
                self.logger.error(f"Provider management error: {e}")

    async def run(self) -> None:
        """
        Entry point for the continuous background worker.
        Spawns all monitoring and proactive loops concurrently.
        """
        self.running = True
        
        # Ensure directory exists for logs
        log_dir = os.path.join(PROJECT_ROOT, "logs")
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # Start concurrent tasks
        tasks = [
            asyncio.create_task(self.heartbeat_loop()),
            asyncio.create_task(self.monitor_main_integrity()),
            asyncio.create_task(self.assign_proactive_tasks()),
            asyncio.create_task(self.manage_providers())
        ]
        
        try:
            await asyncio.gather(*tasks, return_exceptions=True)
        except Exception as e:
            self.logger.critical(f"Worker crashed during run: {e}")
            # Ensure clean shutdown on error if possible
            await self.cleanup()
            
    async def cleanup(self) -> None:
        """Clean shutdown sequence."""
        self.running = False
        try:
            self.status_logger.log_status("Shutdown initiated.")
            # Additional cleanup logic for tasks and connections would go here
            if self.logger:
                self.logger.info("Background worker cleanup completed successfully.")
        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")

if __name__ == "__main__":
    # Example entry point to test the worker directly
    print("Initializing Continuous Background Worker...")
    worker = ContinuousBackgroundWorker()
    asyncio.run(worker.run())
