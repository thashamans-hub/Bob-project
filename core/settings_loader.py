import os
import json
from typing import Dict, Any, Optional
from datetime import datetime

# Ensure the working directory is where expected for relative paths to work correctly
os.chdir(os.path.dirname(os.path.abspath(__file__)) if __name__ != "__main__" else "")
try:
    # Attempt to change to the project root (C:\Users\Genc\Desktop\Bob)
    PROJECT_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
    os.chdir(PROJECT_ROOT)
except FileNotFoundError:
    # Fallback if the path structure differs or is invalid
    pass

# Default paths based on the project context (C:\Users\Genc\Desktop\Bob)
BASE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MEMORY_DIR = os.path.join(BASE_DIR, "memory")
LONG_TERM_MEMORY_FILE = os.path.join(MEMORY_DIR, "long_term.json")
SESSION_HISTORY_FILE = os.path.join(MEMORY_DIR, "session_history.jsonl")

# Environment variable for API keys (secure storage)
ELEVENLABS_API_KEY_ENV = "ELEVENLABS_API_KEY"
OPENROUTER_API_KEY_ENV = "OPENROUTER_API_KEY"

def get_secret(key: str) -> Optional[str]:
    """
    Retrieves a secret value from environment variables.
    Returns None if not found. Never logs the value itself to avoid credential leakage.
    """
    return os.getenv(key)

def load_long_term_memory() -> Dict[str, Any]:
    """
    Loads and returns the long-term memory dictionary.
    Ensures the file exists; creates an empty structure if missing.
    """
    try:
        if not os.path.exists(LONG_TERM_MEMORY_FILE):
            # Create directory if needed
            os.makedirs(os.path.dirname(LONG_TERM_MEMORY_FILE), exist_ok=True)
            with open(LONG_TERM_MEMORY_FILE, "w", encoding="utf-8") as f:
                json.dump({}, f)
            return {}
        
        with open(LONG_TERM_MEMORY_FILE, "r", encoding="utf-8") as f:
            content = f.read()
            if not content.strip():
                return {}
            return json.loads(content)
    except (json.JSONDecodeError, IOError):
        # If corruption occurs, return empty dict to prevent crash; log failure externally if needed
        return {}

def load_session_history() -> list:
    """
    Loads the session history from JSONL file.
    Returns an empty list if file is missing or unreadable.
    """
    try:
        if not os.path.exists(SESSION_HISTORY_FILE):
            # Create directory if needed
            os.makedirs(os.path.dirname(SESSION_HISTORY_FILE), exist_ok=True)
            with open(SESSION_HISTORY_FILE, "w", encoding="utf-8") as f:
                pass
            return []
        
        lines = []
        with open(SESSION_HISTORY_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        lines.append(json.loads(line))
                    except json.JSONDecodeError:
                        # Skip malformed lines but don't crash; potential logging needed here in a full implementation
                        continue
        return lines
    except IOError:
        return []

def save_session_history(session: Dict[str, Any]) -> bool:
    """
    Appends a new session record to the JSONL history file.
    Returns True on success, False if an error occurred.
    """
    try:
        # Ensure directory exists
        os.makedirs(os.path.dirname(SESSION_HISTORY_FILE), exist_ok=True)
        
        with open(SESSION_HISTORY_FILE, "a", encoding="utf-8") as f:
            session['timestamp'] = datetime.utcnow().isoformat() + "Z"  # Simple timestamp for log
            # Use dumps to ensure consistent formatting (e.g., float precision)
            json_str = json.dumps(session, ensure_ascii=False)
            f.write(json_str + "\n")
        return True
    except IOError:
        return False

def get_project_root() -> str:
    """Returns the string path to the project root directory."""
    return BASE_DIR

def get_memory_file_path(file_type: str = "long_term") -> str:
    """Returns the full path for a specific memory file type."""
    if file_type == "long_term":
        return LONG_TERM_MEMORY_FILE
    elif file_type == "session":
        return SESSION_HISTORY_FILE
    else:
        return ""

# Constants derived from the provided context
PROJECT_ID = "bob"
PROJECT_NAME = "Bob Assistant"
DEFAULT_LLM_PROVIDER = "openrouter"  # As implied by notes in long-term memory
