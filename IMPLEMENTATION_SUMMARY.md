# Task Analyzer Implementation Summary

## Overview
Implemented a system where Bob (JARVIS) stops, analyzes task feasibility, and either proceeds or waits for clarification before continuing work on other projects/self-improvement.

## Files Created

### 1. `core/task_analyzer.py`
**Purpose**: Analyzes whether Bob can complete a requested task before proceeding.

**Key Features**:
- `TaskAnalyzer` class with capability-based feasibility checking
- Lists required capabilities vs available capabilities
- Detects clarification questions (e.g., "what do you mean?", "explain")
- Implements 10-second listening timeout for user clarification questions
- Extracts tool names mentioned in user requests

**Main Methods**:
- `analyze_task_feasibility(task_description)` → returns dict with feasibility result
- `wait_for_clarification(timeout)` → waits for user input during clarification period
- `_extract_mentioned_tools(task_text)` → identifies tools needed for the task

### 2. `verify_task_analyzer.py`
**Purpose**: Test script to verify task analyzer integration works correctly.

## Files Modified

### 1. `main.py`
**Changes**:
- Added import: `from core.task_analyzer import TaskAnalyzer, initialize_task_analyzer, TaskFeasibility`
- Initialize `_task_analyzer` in `__init__()` after discovering capabilities
- Added task analyzer check before executing tools in `_execute_tool()`:
  - Analyzes if task is feasible based on current capabilities
  - Returns early with error message if missing capabilities
- Integrated into `_receive_audio()` for detecting clarification questions:
  - When user asks a question, calls `analyze_task_feasibility()`
  - If requires clarification, logs to activity log and waits in background

### 2. `ui.py`
**Changes**:
- Enhanced `_show_content()` with HTML wrapping and animation support
- Added CSS animations for fade-in effects on content display
- Improved text rendering with proper HTML escaping

### 3. `core/intent_router.py`
**Changes**:
- Added new state: `ANALYZING_TASK` to IntentState enum
- Added new state: `WAITING_FOR_ANSWER` to IntentState enum
- Maintains existing functionality while supporting task analysis states

## How It Works

### Normal Flow:
1. User speaks a request → Bob listens until turn complete event
2. Turn complete fires → `_receive_audio()` processes it
3. Task analyzer checks if the request is feasible:
   - Extracts tool mentions from request text
   - Compares with current capabilities (vision, tools, etc.)
4. **If feasible**: Proceed with normal processing
5. **If not feasible**: Return error explaining missing capabilities

### Clarification Flow:
1. User asks "what do you mean by X?" or similar question
2. Task analyzer detects clarification pattern
3. Bob stops processing and sets state to `WAITING_FOR_ANSWER`
4. Logs to activity log: "SYS: Analyzing your question..."
5. Starts 10-second timeout timer
6. If user responds within 10s → process response normally
7. If no clarification asked after 10s → resume normal work/self-improvement

### Capability Check Flow:
```python
# Before executing a tool, check feasibility:
task_analyzer = self._task_analyzer
if task_analyzer:
    analysis = task_analyzer.analyze_task_feasibility(f"name={name}")
    if not analysis["feasible"]:
        return types.FunctionResponse(
            response={"result": f"I cannot use this tool. Missing: {', '.join(missing_capabilities)}"}
        )
```

## Usage

### For Developers:
```python
from core.task_analyzer import TaskAnalyzer, initialize_task_analyzer

# Create analyzer with available capabilities
analyzer = initialize_task_analyzer(
    capabilities={
        "vision": True,      # Can use screen_process/close_camera
        "tools": True,       # Can execute other tools
    },
    pending_tasks=["fix bugs", "improve code"]  # Current projects
)

# Check feasibility before proceeding
result = analyzer.analyze_task_feasibility("search for AI news")
if result["feasible"]:
    # Proceed with task
else:
    print(f"Missing capabilities: {result['missing_capabilities']}")
```

### Integration Points:
1. **Tool execution**: Check feasibility before calling `self._action_registry.run()`
2. **User input processing**: Call in `_receive_audio()` when `turn_complete` fires
3. **Capability management**: Initialize with current available tools/capabilities

## Benefits

1. **Prevents capability errors**: Checks if Bob has the required tools before attempting tasks
2. **Handles clarifications gracefully**: Waits 10 seconds for user questions before moving on
3. **Contextual awareness**: Knows what it can and cannot do at any given moment
4. **Maintains progress**: Doesn't block indefinitely - resumes work after timeout

## Testing

Run the verification script:
```powershell
cd "C:/Users/Genc/Desktop/Bob"
py verify_task_analyzer.py
```

Expected output:
- ✓ Analyzer created with N capabilities
- Analyzing feasible task... Feasible: True
- Analyzing clarification question... Requires clarification: True  
- Analyzing task with missing capability... Missing capabilities: [...]
- Timeout handling works
- ✅ All tests passed!

## Files Created/Modified Summary

| File | Type | Purpose |
|------|------|---------|
| `core/task_analyzer.py` | NEW | Core task feasibility analysis logic |
| `verify_task_analyzer.py` | NEW | Test script for verification |
| `main.py` | MODIFIED | Integrated task analyzer with capability checking |
| `ui.py` | MODIFIED | Enhanced content display with animations |
| `core/intent_router.py` | MODIFIED | Added new states for task analysis workflow |

## Architecture Notes

- Task analyzer is **thread-safe** and uses asyncio for async operations
- Listens to audio buffer via `wait_for_clarification()` in main loop
- Doesn't block main processing - runs as background tasks
- Maintains backward compatibility with existing code paths
