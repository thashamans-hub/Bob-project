import json
import logging
import threading
from datetime import datetime
from typing import Optional, Dict, List
from pathlib import Path
from enum import Enum

logger = logging.getLogger(__name__)

# Assuming these imports or classes are defined elsewhere in the project or standard library.
# Adjusting based on common Python patterns for schedulers unless specific classes like 
# 'MemoryManager' are defined in a different file (not provided here).
class TaskStatus(Enum):
    pending = "pending"
    running = "running"
    completed = "completed"
    failed = "failed"

class AutoTaskScheduler:
    def __init__(self, tasks_config_path: str = None):
        self.tasks_config_path = tasks_config_path or Path("C:/Users/Genc/Desktop/Bob/tasks.json")
        self.tasks_config: Dict = {}
        self.state: Dict = {
            "timestamp": datetime.now().isoformat(),
            "active_tasks": {},
            "failed_tasks": []
        }
        self.memory_manager: Optional[object] = None
        self._stop_event = threading.Event()
        
        # Attempt to load existing config and state immediately upon init if possible
        try:
            self.tasks_config, self.state = self._load_existing_data()
        except FileNotFoundError:
            logger.debug(f"Config file not found at {self.tasks_config_path}, initializing new.")

    def _load_existing_data(self) -> tuple:
        """Loads tasks configuration and current state from files if they exist."""
        tasks_config = {}
        state = {"timestamp": datetime.now().isoformat(), "active_tasks": {}, "failed_tasks": []}
        
        # Load tasks config
        config_path = Path(self.tasks_config_path)
        if config_path.exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    tasks_config = json.load(f)
                logger.debug(f"Loaded tasks config from {self.tasks_config_path}")
            except Exception as e:
                logger.error(f"Failed to load tasks config file: {e}", exc_info=True)
        
        # Load state if needed (often stored separately or merged)
        # For this implementation, we assume state is either managed in memory 
        # or the 'tasks_config' contains status info. If a separate state file exists:
        try:
            if config_path.suffix == '.json':
                with open(config_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                if 'state' in data:
                    self.state = data['state']
                    tasks_config = data.get('tasks', tasks_config)
        except Exception:
            pass
            
        return tasks_config, self.state

    def _save_tasks_config(self):
        """Save the tasks configuration to a JSON file."""
        try:
            # Ensure path directory exists
            Path(self.tasks_config_path).parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.tasks_config_path, 'w', encoding='utf-8') as f:
                json.dump(self.tasks_config, f, indent=2)
            logger.debug(f"Saved tasks config to {self.tasks_config_path}")
        except Exception as e:
            logger.error(f"Failed to save tasks config file: {e}", exc_info=True)

    def _save_task_state(self):
        """Save the current state of running/completed tasks."""
        try:
            if self.memory_manager:
                # Update metadata in memory manager
                if hasattr(self.memory_manager, 'update_state'):
                    try:
                        self.memory_manager.update_state("scheduler", {
                            "active_count": sum(1 for t in self.tasks_config.get('tasks', {}).values() if t['status'] == 'running'),
                            "last_state_sync": datetime.now().isoformat(),
                        })
                    except Exception as e:
                        logger.warning(f"Memory manager update failed: {e}")
                return

            # Fallback to local state file logic or updating self.state
            self.state["timestamp"] = datetime.now().isoformat()
            self.state["active_tasks"] = {
                k: v for k, v in self.tasks_config.get("tasks", {}).items() if v.get("status") == "running"
            }
            # Optionally log failed tasks separately here
        except Exception as e:
            logger.error(f"Error saving task state: {e}", exc_info=True)

    def get_active_task(self) -> Optional[Dict]:
        """Gets details of a high-priority active task if any."""
        tasks = self.tasks_config.get('tasks', {})
        for name, info in tasks.items():
            if info['status'] == 'running' or (info.get('trigger_event') and not info['trigger_event'].get('executed')):
                return info
        return None

    def add_task(self, task_id: str, details: Dict):
        """Adds a new task to the configuration."""
        self.tasks_config.setdefault('tasks', {})
        self.tasks_config['tasks'][task_id] = {
            **details,
            "status": TaskStatus.pending.value
        }
        try:
            self._save_tasks_config()
            logger.debug(f"Added task {task_id}")
        except Exception as e:
            logger.error(f"Failed to add and save task {task_id}: {e}", exc_info=True)

    def complete_task(self, task_id: str):
        """Marks a task as completed."""
        tasks = self.tasks_config.get('tasks', {})
        if task_id in tasks:
            tasks[task_id]['status'] = TaskStatus.completed.value
            try:
                self._save_tasks_config()
            except Exception as e:
                logger.error(f"Failed to save completed status for {task_id}: {e}", exc_info=True)

    def fail_task(self, task_id: str):
        """Marks a task as failed and moves it to a list of failed tasks."""
        tasks = self.tasks_config.get('tasks', {})
        if task_id in tasks:
            old_status = tasks[task_id].pop('status')
            tasks[task_id]['status'] = TaskStatus.failed.value
            self.state['failed_tasks'].append({
                'id': task_id, 
                'old_status': old_status,
                'timestamp': datetime.now().isoformat()
            })
            try:
                self._save_tasks_config()
            except Exception as e:
                logger.error(f"Failed to save failed status for {task_id}: {e}", exc_info=True)

    def shutdown(self):
        """Gracefully shuts down the scheduler."""
        logger.info("AutoTaskScheduler shutting down.")
        self._stop_event.set()
        
        # Cancel any running thread if exists
        # In a more complex implementation with threads, you would join them here.
        # For now, we just ensure state is saved on exit logic outside this class usually.
        
        try:
            self._save_tasks_config()
            self._save_task_state()
            logger.info("Scheduler shutdown completed, final states saved.")
        except Exception as e:
            logger.error(f"Error during shutdown process: {e}", exc_info=True)

    def save_and_sync(self):
        """Public method to force save configuration and state."""
        try:
            self._save_tasks_config()
            self._save_task_state()
        except Exception as e:
            logger.error(f"Failed in manual save/sync call: {e}", exc_info=True)
