import asyncio
import logging
import os
import shutil
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime

# Internal imports (assuming standard structure based on context)
try:
    from core.logger import setup_logger
    from core.config_manager import ConfigManager
    from core.network_service import NetworkService
    from core.task_scheduler import AutoScheduler
    from core.llm_client import LLMClient
    # Try to import local modules if they exist, otherwise handle gracefully
    try:
        from utils.project_manager import ProjectManager
    except ImportError:
        ProjectManager = None
except ImportError as e:
    print(f"Critical missing dependency for continuous work module: {e}")
    sys.exit(1)

logger = logging.getLogger("continuous_work")

class ContinuousWorkManager:
    def __init__(self, project_path: Path = None):
        self.project_path = Path(project_path) if project_path else Path.cwd()
        
        # Initialize core components
        self.config = ConfigManager(self.project_path / ".bob_config.json")
        self.logger_instance = setup_logger("continuous_work", level=logging.INFO)
        self.network_service = NetworkService(host=None, port=0)  # Default network init
        
        # Task management state
        self.running_tasks: Dict[str, asyncio.Task] = {}
        
        # Scheduler instance
        self.auto_scheduler = AutoScheduler(max_concurrent=2, timeout=3600)
        
        # LLM Client initialization
        self.llm_client = None
        
        # State persistence
        self._temp_dir = self.project_path / ".bob_temp"
        self._temp_dir.mkdir(exist_ok=True)
        
    async def start(self) -> None:
        """Initialize the continuous work manager."""
        logger.info("Starting Continuous Work Manager...")
        try:
            # Setup LLM client based on config
            if self.config.api_keys and "openrouter" in self.config.api_keys:
                await self.init_llm_client()
            
            # Start background monitoring
            await asyncio.create_task(self._health_monitor_loop())
            logger.info("Continuous Work Manager started.")
        except Exception as e:
            logger.error(f"Failed to start manager: {e}")
            raise

    async def init_llm_client(self) -> None:
        """Initialize the LLM client with configured providers."""
        try:
            self.llm_client = LLMClient()
            # Connect to first available provider in config
            for provider in ["openrouter"]:
                if provider in self.config.api_keys:
                    await self.llm_client.connect(provider=provider, api_key=self.config.api_keys[provider])
                    logger.info(f"Connected to {provider} successfully.")
                    break
        except Exception as e:
            logger.error(f"Failed to initialize LLM client: {e}")
        
    async def integrate_openrouter(self) -> None:
        """Routine for integrating or checking OpenRouter capabilities."""
        try:
            if "openrouter" in self.config.api_keys:
                # Ensure client is connected
                if not self.llm_client or getattr(self.llm_client, '_connected', False):
                    await self.llm_client.connect(provider="openrouter", api_key=self.config.api_keys.get("openrouter"))
                    logger.info("OpenRouter connection established.")
                else:
                    logger.info("OpenRouter already connected.")
            else:
                logger.warning("No OpenRouter API key configured in config file.")
        except Exception as e:
            logger.error(f"OpenRouter integration failed: {e}")
            # Continue execution despite failure to maintain "continuous work"
            
    async def monitor_system_health(self) -> None:
        """Monitor system resources and performance."""
        try:
            metrics = await self.network_service.get_network_metrics() if self.config.monitor_network else {}
            # Log health event
            logger.info(f"Health Check Metrics: {metrics}")
        except Exception as e:
            logger.error(f"System health monitoring failed: {e}")
            
    async def _health_monitor_loop(self) -> None:
        """Background task for system health."""
        while not getattr(self, '_shutdown_flag', False):
            try:
                if self.config.monitor_network:
                    await self.network_service.ping()
                # Simulate periodic check
                await asyncio.sleep(60) 
            except Exception as e:
                logger.debug(f"Heartbeat error (ignored): {e}")

    async def assign_improvement_task(self, task_name: str, priority: int = 0) -> None:
        """Assign a specific improvement task to the scheduler."""
        try:
            task_def = {
                "name": task_name,
                "priority": priority,
                "type": "improvement",
                "timestamp": datetime.now().isoformat()
            }
            self.auto_scheduler.enqueue(task_def)
            logger.info(f"Assigned task '{task_name}' with priority {priority}")
        except Exception as e:
            logger.error(f"Failed to assign self-improvement task '{task_name}': {e}")
            # Log trace for debugging but do not stop the system
            import traceback
            traceback.print_exc()

    async def shutdown_gracefully(self) -> None:
        """Stop all background tasks and save state."""
        logger.info("Shutting down continuous work manager...")
        
        # Set shutdown flag to stop health loop
        self._shutdown_flag = True
        
        # Cancel all running tasks
        for name, task in self.running_tasks.items():
            task.cancel()
            
        # Wait for them to finish or timeout
        try:
            await asyncio.gather(*[t for t in self.running_tasks.values() if not t.done()], return_exceptions=True)
        except Exception:
            pass
            
        # Save pending tasks to disk
        try:
            tasks_to_save = []
            while self.auto_scheduler.has_pending():
                task_data = self.auto_scheduler.dequeue_task()
                tasks_to_save.append(task_data)
                
            task_file = self._temp_dir / "pending_tasks.jsonl"
            with open(task_file, 'a') as f:
                for task in tasks_to_save:
                    f.write(f"{task}\n")
            
            logger.info(f"Saved {len(tasks_to_save)} pending tasks to {task_file}")
        except Exception as e:
            logger.error(f"Failed to save pending tasks: {e}")
            
        # Clean up temp directory if desired (optional, depending on config)
        # self._cleanup_temp() 

    def _cleanup_temp(self):
        """Remove temporary generated files."""
        try:
            shutil.rmtree(self._temp_dir, ignore_errors=True)
            logger.info("Cleaned up temporary directory.")
        except Exception as e:
            logger.error(f"Failed to clean temp dir: {e}")

    def register_task_callback(self, task_name: str, callback: Callable) -> None:
        """Register a callback to be executed when a task completes."""
        self.running_tasks[task_name] = asyncio.create_task(callback())
        
    async def run_dev_agent_loop(self) -> None:
        """Main loop for the development agent: analyze, plan, and execute small steps."""
        try:
            while True:
                # 1. Check if we need to assign a new task based on context or schedule
                if self.auto_scheduler.has_pending():
                    next_task = self.auto_scheduler.dequeue_task()
                    
                    # In a real system, this would fetch an agent instance
                    # For now, we simulate the loop by checking dependencies
                    logger.info(f"Processing queued task: {next_task.get('name')}")
                    
                elif not getattr(self, '_shutdown_flag', False):
                    # If no pending tasks and not shutting down, perhaps trigger self-improvement
                    await self.assign_improvement_task("routine_code_review", priority=1)
                
                await asyncio.sleep(5.0) # Polling interval
                
        except asyncio.CancelledError:
            logger.info("Dev agent loop cancelled.")
        except Exception as e:
            logger.error(f"Critical error in dev agent loop: {e}")
