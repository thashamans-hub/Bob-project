import asyncio
import logging
from typing import Any, Callable, Dict, List, Optional
from enum import Enum

logger = logging.getLogger(__name__)


class IntentState(Enum):
    IDLE = "IDLE"
    MATCHING_INTENT = "MATCHING_INTENT"
    ANALYZING_TASK = "ANALYZING_TASK"
    EXECUTING_ACTION = "EXECUTING_ACTION"
    HANDLING_RESPONSE = "HANDLING_RESPONSE"
    WAITING_FOR_ANSWER = "WAITING_FOR_ANSWER"
    COMPLETED = "COMPLETED"
    ERROR = "ERROR"


class StatusLogger:
    def log_info(self, message: str):
        print(f"[INFO] {message}")

    def log_error(self, message: str):
        print(f"[ERROR] {message}")
        logger.error(message)

    def log_success(self, message: str):
        print(f"[SUCCESS] {message}")


class IntentRouter:
    def __init__(self):
        self.intents = [
            {
                "pattern": r"^who are you|^hallo|^hi",
                "action": "greet",
                "handler": None,
            },
            {
                "pattern": r"^stop|^halt|^quit",
                "action": "stop",
                "handler": lambda result: print("Stopping..."),
            },
        ]
        self.status_logger = StatusLogger()
        self.current_intent_state = IntentState.IDLE

    async def route(self, text: str) -> Optional[Dict[str, Any]]:
        """Route input text to the appropriate intent/action."""
        matched_intent = None
        match_data = {"text": text}

        self.current_intent_state = IntentState.MATCHING_INTENT
        
        # Clean text for matching (basic lowercase strip)
        clean_text = text.lower().strip()
        
        if not clean_text:
            self.status_logger.log_info("No input received.")
            return None

        for intent in self.intents:
            import re
            pattern_str = intent["pattern"]
            try:
                if re.search(pattern_str, clean_text):
                    matched_intent = intent
                    break
            
            except Exception as e:
                logger.warning(f"Pattern matching failed for {pattern_str}: {e}")
        
        self.status_logger.log_info(f"Matched intent pattern: {matched_intent['action'] if matched_intent else 'None'}")
        
        if matched_intent and matched_intent["action"]:
            await self._execute_action(matched_intent["action"], matched_intent["handler"], match_data)
        else:
            # Default to general conversation or error handling
            await self._handle_general_conversation(text, clean_text)

    async def _execute_action(self, action_func: Any, handler_func: Optional[Callable], data: Dict):
        """Execute the identified action with proper error handling."""
        self.current_intent_state = IntentState.EXECUTING_ACTION
        
        try:
            result = None
            
            if isinstance(action_func, asyncio.Coroutine):
                # Awaitable function (async)
                result = await action_func(**data)
            elif callable(action_func):
                # Synchronous or callable object with call method
                result = action_func(data.get("clean_text", ""))
            
            if result and hasattr(result, "success"):
                success = result.success
            else:
                # Assume success unless explicit failure state
                success = result is not None

            if success:
                await self._handle_success(handler_func, result)
            else:
                await self._handle_failure(handler_func, str(result))
                
        except Exception as e:
            error_msg = f"Action execution failed for '{data.get('clean_text', '')}': {str(e)}"
            logger.error(error_msg)
            self.status_logger.log_error(f"ACTION_EXECUTION_ERROR: {error_msg}")
            await self._handle_failure(handler_func, error_msg)

    async def _handle_success(self, handler_func: Optional[Callable], result):
        """Handle successful action execution."""
        if handler_func:
            try:
                await handler_func(result)
            except Exception as e:
                logger.warning(f"Handler callback failed: {e}")
        
        self.current_intent_state = IntentState.COMPLETED

    async def _handle_failure(self, handler_func: Optional[Callable], error_message: str):
        """Handle action failure with fallback."""
        logger.error(f"Error message: {error_message}")
        if handler_func:
            try:
                # Pass error to handler if it can handle errors
                await handler_func(error_message)
            except Exception as e:
                logger.error(f"Handler failed on error too: {e}")
        
        self.current_intent_state = IntentState.ERROR
        self.status_logger.log_error(f"Handling failure: {error_message}")

    async def _handle_general_conversation(self, text: str, clean_text: str):
        """Handle inputs that did not match any known intent."""
        response = f"I didn't understand that. You said: '{text}'"
        logger.info(response)
        
        if callable(self.intents[-1].get("handler")):
            try:
                await self.intents[-1]["handler"](response)
            except Exception as e:
                logger.warning(f"General handler failed: {e}")
        
        self.current_intent_state = IntentState.COMPLETED
