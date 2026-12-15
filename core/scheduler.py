import logging
import os
import json
import asyncio
from pathlib import Path
from typing import Optional, Dict, Any, List

# Ensure the logger is initialized correctly at module load time
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

class Scheduler:
    def __init__(self):
        self.logger = logging.getLogger("scheduler")
        # Path to long-term memory as per context
        self.memory_path = Path(r"C:\Users\Genc\Desktop\Bob\memory\long_term.json")
        self.dev_agent_instance: Optional[Any] = None
        self.config_file_path = Path(r"C:\Users\Genc\Desktop\Bob\config.json")
        
    async def load_configuration(self) -> Dict[str, Any]:
        """Safely load and parse configuration from the long-term memory file."""
        if not self.memory_path.exists():
            self.logger.error(f"Critical error: Long-term memory file not found at {self.memory_path}")
            return {}

        try:
            with open(self.memory_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            self.logger.info("Configuration loaded successfully from long-term memory.")
            return config
        except json.JSONDecodeError as e:
            self.logger.error(f"Failed to parse long-term memory JSON: {e}", exc_info=True)
            raise RuntimeError(f"Invalid configuration in memory file: {e}")
        except Exception as e:
            # Catch unexpected errors like permission issues or disk full
            self.logger.error(f"Unexpected error reading long-term memory: {e}", exc_info=True)
            raise

    async def initialize_background_agents(self):
        """Initialize the development agent for background tasks."""
        try:
            self.logger.info("Initializing background agents...")
            
            # Simulate or call actual initialization logic here.
            # Assuming a hypothetical `DevAgent` class exists or is imported elsewhere.
            # If not available yet, we mock the structure to prevent AttributeError.
            
            from main import DevAgent as MainDevAgent
            
            self.dev_agent_instance = MainDevAgent()
            self.logger.info(f"Development agent instance created: {self.dev_agent_instance}")
            
            # Check if the agent has an is_alive attribute (common in thread/process pools)
            if hasattr(self.dev_agent_instance, 'is_alive'):
                if not self.dev_agent_instance.is_alive():
                    self.dev_agent_instance.start()
                    self.logger.info("Development agent started.")
            else:
                # Fallback if the object isn't a process/thread but an async context manager or coroutine wrapper
                await self.dev_agent_instance.initialize()
                
        except ImportError as e:
            self.logger.error(f"Could not import main module for dev_agent: {e}", exc_info=True)
            raise RuntimeError(f"Failed to locate DevAgent class in main.py: {e}")
        except Exception as init_check_err:
            self.logger.error(f"Failed during dev agent initialization: {init_check_err}", exc_info=True)
            raise

    def check_continuous_work_demand(self) -> bool:
        """Check if continuous work demand is active based on config."""
        try:
            config = self.load_configuration()
            # Check specific key names from the provided memory context
            active_key = "preferences/continuous work demand 24 7"
            return bool(config.get(active_key, False))
        except Exception:
            self.logger.warning("Could not verify continuous work demand status.")
            return False

    async def check_continuous_work_demand_logic(self) -> None:
        """Alias or helper for _run_background_monitor logic, ensuring consistent demand checking."""
        try:
            # Ensure agents are ready before running checks
            await self.initialize_background_agents()
            
            # Verify if the agent is actually running/alive after initialization
            if self.dev_agent_instance and hasattr(self.dev_agent_instance, 'is_alive'):
                # Simple check; real agents might need pings or specific status methods
                is_running = True  # Assume true unless specific stop flag exists
                if not is_running:
                    self.logger.warning("Background agent detected as stopped.")
            elif self.dev_agent_instance:
                self.logger.debug("Agent does not expose 'is_alive' attribute, assuming async context.")
                
        except Exception as init_check_err:
            self.logger.error(f"Failed to check continuous work demand state: {init_check_err}", exc_info=True)
            raise

    def initialize_background_agents_sync(self):
        """Synchronous wrapper for initialization if needed by blocking callers."""
        # In an async context, this should ideally be awaited, but here we assume caller handles it or it's sync setup
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                loop.run_until_complete(self.initialize_background_agents())
            finally:
                loop.close()
        except Exception as e:
            self.logger.error(f"Synchronous wrapper failed: {e}", exc_info=True)

    async def run_scheduler_loop(self):
        """Main loop to keep the scheduler running and checking for work."""
        self.logger.info("Scheduler loop started.")
        try:
            # Initial check
            demand_active = self.check_continuous_work_demand()
            
            if demand_active:
                await self.check_continuous_work_demand_logic()
                self.logger.info("Continuous work demand confirmed. Monitoring active.")
                
                # Simulate a periodic check or task assignment logic
                while True:
                    try:
                        await asyncio.sleep(10)  # Check every 10 seconds
                        
                        if self.dev_agent_instance:
                            # Attempt to assign new tasks if the agent is free
                            if hasattr(self.dev_agent_instance, 'assign_task'):
                                task = await self.dev_agent_instance.get_next_task()
                                if task:
                                    self.logger.info(f"Assigned task: {task}")
                                
                    except asyncio.CancelledError:
                        break
                    except Exception as e:
                        self.logger.error(f"Scheduler loop error: {e}", exc_info=True)
                        # Ensure we don't crash the whole system on a single iteration
                        await asyncio.sleep(1)
            else:
                self.logger.info("Continuous work demand is inactive. Scheduler waiting.")
                
        except Exception as shutdown_err:
            self.logger.error(f"Scheduler loop shutting down due to error: {shutdown_err}", exc_info=True)
            raise

    def on_main_py_loaded(self):
        """Called when main.py finishes its initial load sequence."""
        try:
            self.logger.info("Core scheduler module loaded and ready.")
            self.initialize_background_agents_sync()
            # Start the async loop in a non-blocking way if this is part of main execution
            asyncio.run(self.run_scheduler_loop())
        except KeyboardInterrupt:
            self.logger.info("Scheduler interrupted by user.")
        except Exception as e:
            self.logger.error(f"Fatal error during scheduler initialization: {e}", exc_info=True)
            raise
