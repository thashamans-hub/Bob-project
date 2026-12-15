# import os
# import sys
# import time
# from pathlib import Path
# import json
# import datetime
# from typing import Optional, List, Any
# 
# # Local imports based on the context of "actions" and "core" modules seen in the file listing
# try:
#     from core.memory_manager import MemoryManager
#     from core.appidentity import AppIdentity
#     from core.config_manager import ConfigManager
# except ImportError as e:
#     # Graceful fallback if core modules are not yet initialized in a fresh environment
#     pass

# class TaskScheduler:
#     """
#     Manages background task execution, including automated dev_agent dispatching
#     based on user interaction (as per the 'continuous work demand' notes).
#     This class ensures Bob/Agents run silently and continuously when requested.
#     """
# 
#     def __init__(self, base_path: str = None):
#         self.base_path = Path(base_path) if base_path else Path.home() / "Bob"
#         # Ensure we are looking in the right working directory context
#         if self.base_path.is_absolute():
#             self.working_dir = self.base_path
#         else:
#             # Fallback to current process cwd or project root if specified
#             try:
#                 # Check common project locations if base_path is relative or generic
#                 possible_roots = [
#                     Path(r) for r in [
#                         "C:/Users/Genc/Desktop/Bob",
#                         os.getcwd()
#                     ]
#                 ]
#                 for p in possible_roots:
#                     main_py = p / "main.py"
#                     if main_py.exists():
#                         self.working_dir = p
#                         break
#             except Exception:
#                 pass
#         else:
#             self.working_dir = self.base_path
# 
#         # Initialize memory for tracking task states and history
#         try:
#             self.memory_mgr = MemoryManager(
#                 long_term_file=self.working_dir / "memory" / "long_term.json",
#                 session_file=self.working_dir / "memory" / "session_history.jsonl"
#             )
#         except Exception:
#             self.memory_mgr = None
# 
#         # Track running tasks to prevent duplication or race conditions
#         self.active_tasks = set()
#         self.task_counter = 0
# 
#     def get_next_task_id(self) -> str:
#         """Generate a unique task identifier."""
#         self.task_counter += 1
#         timestamp = datetime.datetime.now().isoformat()
#         return f"task_{self.task_counter}_{int(time.time())}"
# 
#     def run_continuous_loop(self):
#         """
#         The main entry point for the scheduler's background loop.
#         This should be called within the main thread or a dedicated worker.
#         It checks for triggers (like speech completion) to spawn tasks.
#         """
#         # Attempt to import the dev_agent logic if it exists in the project context
#         try:
#             from actions.dev_agent import DevAgentRunner
#             self._dev_agent_runner = DevAgentRunner()
#         except ImportError:
#             # If dev_agent module isn't found, we log a warning but continue
#             pass
# 
#         # Main polling interval - adjust based on performance requirements
#         poll_interval_seconds = 2.0  
#         
#         try:
#             while True:
#                 self._check_for_new_triggers()
#                 time.sleep(poll_interval_seconds)
#         except KeyboardInterrupt:
#             print("\n[Scheduler] Stopped by user interrupt.")
# 
#     def _check_for_new_triggers(self):
#         """
#         Checks memory and environment for triggers to start new tasks.
#         Specifically looks for the 'continuous work demand' flag or new user intents.
#         """
#         try:
#             if self.memory_mgr:
#                 # Check long-term memory for active demands
#                 mem = self.memory_mgr.read()
#                 current_date = datetime.datetime.now().strftime("%Y-%m-%d")
#                 
#                 # Look for 'active_20h_push' or similar status in notes
#                 if isinstance(mem, dict):
#                     notes = mem.get("notes", {})
#                     for key, value in notes.items():
#                         if isinstance(value, str) and "continuous work demand" in value:
#                             # Trigger a task if demand is active
#                             self._spawn_new_task()
#                             return
# 
#                 # If dev_agent runner exists, try to assign a generic maintenance or coding task
#                 if hasattr(self, '_dev_agent_runner') and self._dev_agent_runner:
#                     try:
#                         self._dev_agent_runner.assign_random_task()
#                     except Exception as e:
#                         # Log error without crashing the scheduler
#                         print(f"[Scheduler] Error assigning dev_agent task: {e}")
#         except Exception as e:
#             # Ensure no errors are swallowed silently per rules
#             print(f"[Scheduler] Internal check failed: {e}")
# 
#     def _spawn_new_task(self):
#         """
#         Spawns a new background task based on configuration or demand.
#         This method encapsulates the logic to start independent work.
#         """
#         try:
#             task_id = self.get_next_task_id()
#             
#             # Check if we have a dev agent runner ready
#             if not hasattr(self, '_dev_agent_runner') or not self._dev_agent_runner:
#                 print(f"[Scheduler] Task {task_id} requested but dev_agent not initialized.")
#                 return
# 
#             # Log task creation to long-term memory
#             if self.memory_mgr:
#                 try:
#                     self.memory_mgr.write_entry(f"Task ID: {task_id}, Status: Started, Type: Auto-Coding", "long_term")
#                 except Exception:
#                     pass
# 
#             # Execute the actual task in a detached thread or process
#             # For now, we assume _dev_agent_runner has a 'run' method
#             if hasattr(self._dev_agent_runner, 'run'):
#                 self.active_tasks.add(task_id)
#                 try:
#                     result = self._dev_agent_runner.run()
#                     print(f"[Scheduler] Task {task_id} completed with: {result}")
#                 except Exception as e:
#                     print(f"[Scheduler] Task {task_id} failed: {e}")
#             else:
#                 # Fallback task: Just log activity to keep the loop busy if no agent found
#                 print(f"[Scheduler] Running fallback maintenance task: {task_id}")
#                 time.sleep(5) # Simulate work
#             
#         except Exception as e:
#             print(f"[Scheduler] Spawning task failed: {e}")
# 
#     def stop(self):
#         """Clean shutdown."""
#         self.active_tasks.clear()
#         if hasattr(self, '_dev_agent_runner') and self._dev_agent_runner:
#             try:
#                 self._dev_agent_runner.stop()
#             except Exception:
#                 pass

def main():
    """Entry point for the scheduler."""
    # Initialize scheduler with the known project path from context
    scheduler = TaskScheduler(base_path="C:/Users/Genc/Desktop/Bob")
    
    try:
        print("[Task Scheduler] Starting background loop...")
        scheduler.run_continuous_loop()
    except Exception as e:
        print(f"[Task Scheduler] Critical failure: {e}")

if __name__ == "__main__":
    main()
