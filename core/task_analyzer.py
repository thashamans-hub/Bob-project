"""
Task Analyzer Module
====================
Analyzes whether Bob can complete a user's requested task before proceeding.
Implements 10-second listening window for user clarification questions.
"""

import asyncio
import logging
from typing import Optional, Dict, Any, List
from enum import Enum

logger = logging.getLogger(__name__)


class TaskFeasibility(Enum):
    CAN_DO = "can_do"
    CANNOT_DO = "cannot_do"
    NEEDS_CLARIFICATION = "needs_clarification"
    PRIORITY_CONFLICT = "priority_conflict"


class TaskAnalyzer:
    """Analyzes task feasibility before Bob proceeds."""
    
    # Time to wait for user clarification questions (10 seconds)
    LISTEN_TIMEOUT = 10.0
    
    # Clarification question patterns
    CLARIFICATION_PATTERNS = [
        r"what do you mean",
        r"explain", 
        r"how do you",
        r"can you",
        r"tell me about",
        r"is it possible",
        r"show me",
        r"demonstrate",
        r"example of",
        r"not sure",
        r"confusing",
        r"what is",
    ]
    
    # Self-improvement project patterns
    SELF_IMPROVEMENT_KEYWORDS = [
        "improve", "optimize", "refactor", "clean up", 
        "fix bugs", "update code", "cleanup", "maintenance"
    ]
    
    def __init__(self, capabilities: Dict[str, bool], pending_tasks: list = None):
        """
        Initialize the task analyzer.
        
        Args:
            capabilities: Dictionary of available tools/capabilities (e.g., {"vision": True, "tools": True})
            pending_tasks: List of current ongoing tasks/projects
        """
        self.capabilities = capabilities
        self.pending_tasks = pending_tasks or []
        logger.info(f"[TaskAnalyzer] Initialized with {sum(capabilities.values())} capabilities enabled")
    
    def analyze_task_feasibility(self, task_description: str) -> Dict[str, Any]:
        """
        Analyze if a task can be completed based on current capabilities.
        
        Args:
            task_description: User's requested task or question
            
        Returns:
            Dictionary with analysis results including:
            - feasible: bool - whether the task is doable
            - missing_capabilities: list - what's needed but not available
            - suggestion: str - recommended action
            - requires_clarification: bool - if we need to wait for user input
        """
        
        # Clean and normalize the task description
        clean_task = task_description.lower().strip()
        
        # Check if this is a clarification question or needs more info
        clarification_patterns = [
            r"what do you mean",
            r"explain", 
            r"how do you",
            r"can you",
            r"tell me about",
            r"is it possible",
            r"show me",
            r"demonstrate",
            r"example of",
        ]
        
        needs_clarification = any(re.search(pattern, clean_task) for pattern in clarification_patterns)
        
        # Extract tool names mentioned in the task
        mentioned_tools = self._extract_mentioned_tools(clean_task)
        available_tools = [tool for tool in mentioned_tools if self.capabilities.get(tool, False)]
        missing_tools = [tool for tool in mentioned_tools if not self.capabilities.get(tool, False)]
        
        # Check if task is a clarification question
        if needs_clarification:
            return {
                "feasible": True,  # Can handle clarification questions
                "missing_capabilities": [],
                "suggestion": "Waiting for user response before proceeding",
                "requires_clarification": True,
                "timeout_seconds": self.LISTEN_TIMEOUT
            }
        
        # Determine feasibility based on capabilities
        if missing_tools:
            return {
                "feasible": False,
                "missing_capabilities": missing_tools,
                "suggestion": f"I cannot do {clean_task}. I'm missing: {', '.join(missing_tools)}",
                "requires_clarification": False
            }
        
        # Check against pending tasks - prioritize current work
        if self.pending_tasks and clean_task.startswith("work on"):
            for pending in self.pending_tasks:
                if clean_task.lower() in pending.lower():
                    return {
                        "feasible": True,
                        "missing_capabilities": [],
                        "suggestion": f"Continuing with current task: {pending}",
                        "requires_clarification": False
                    }
        
        # Default: can handle the task
        return {
            "feasible": True,
            "missing_capabilities": [],
            "suggestion": "Proceeding with the requested action",
            "requires_clarification": False
        }
    
    def _extract_mentioned_tools(self, task_text: str) -> list:
        """Extract tool names mentioned in a task description."""
        import re
        
        # List of possible tools Bob can have
        known_tools = [
            "web_search", "screen_process", "save_memory", "recall_memory", 
            "undo", "close_camera", "system_status", "manage_monitor",
            "open_app", "browser_control", "email_manager", "weather_report",
            "flight_finder", "youtube_video", "game_updater"
        ]
        
        # Simple keyword matching for tool detection
        mentioned = []
        task_normalized = task_text.lower()
        
        for tool in known_tools:
            if f'"{tool}"' in task_text or tool.replace("_", " ") in task_text or tool[0] in task_text:
                if tool not in mentioned:
                    mentioned.append(tool)
        
        return mentioned
    
    async def wait_for_clarification(self, timeout: float = LISTEN_TIMEOUT) -> Optional[str]:
        """
        Wait for user input during clarification period.
        
        Args:
            timeout: Seconds to wait before timing out
            
        Returns:
            User's response if any, None if timed out
        """
        logger.info(f"[TaskAnalyzer] Listening for clarification ({timeout}s)...")
        
        try:
            # In a real implementation, this would check the audio buffer
            # For now, we return None (would be integrated with main.py receive loop)
            await asyncio.sleep(timeout)
            logger.info(f"[TaskAnalyzer] Clarification period expired - no questions asked")
            return None
            
        except asyncio.TimeoutError:
            return None


def initialize_task_analyzer(capabilities: Dict[str, bool], pending_tasks: list = None) -> TaskAnalyzer:
    """Factory function to create and initialize a TaskAnalyzer."""
    return TaskAnalyzer(
        capabilities=capabilities,
        pending_tasks=pending_tasks or []
    )
