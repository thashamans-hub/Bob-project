import os
from dataclasses import dataclass, field
from typing import Optional, Dict, Any
from pathlib import Path

# ==============================================================================
# JARVIS CONFIGURATION MODULE
# ==============================================================================
# This module centralizes all runtime settings, environment variables,
# provider configurations, and path constants for the JARVIS agent.
# It ensures consistency across actions and prevents hardcoded paths where possible.
# ==============================================================================

class Field:
    """Configuration field descriptor for providers."""
    def __init__(self, name: str, label: str, kind: str = "text", 
                 default: Any = None, required: bool = True, 
                 hint: str = "", choices: tuple = (), advanced: bool = False):
        self.name = name
        self.label = label
        self.kind = kind
        self.default = default
        self.required = required
        self.hint = hint
        self.choices = choices
        self.advanced = advanced

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "label": self.label,
            "kind": self.kind,
            "default": self.default,
            "required": self.required,
            "hint": self.hint,
            "choices": list(self.choices) if self.choices else [],
            "advanced": self.advanced
        }

# ==============================================================================
# PATH CONSTANTS
# ==============================================================================
# These paths are authoritative for the JARVIS runtime.
# DO NOT change these unless you understand the directory structure implications.
# ==============================================================================

ROOT_DIR = Path("C:/Users/Genc/Desktop/Bob")
MEMORY_DIR = ROOT_DIR / "memory"
LONG_TERM_MEMORY_FILE = MEMORY_DIR / "long_term.json"
SESSION_HISTORY_FILE = MEMORY_DIR / "session_history.jsonl"
DASHBOARD_DIR = ROOT_DIR / "dashboard"
DASHBOARD_STATIC_DIR = DASHBOARD_DIR / "static"

# Project paths (legacy/migrated references)
JARVIS_PROJECTS_PATH = Path("C:/Users/Genc/Desktop/JarvisProjects")
MARK_LVI_MAIN_PATH = Path("C:/Users/Genc/Desktop/Mark-LVI-main")

# Audio directories
AUDIO_CACHE_DIR = ROOT_DIR / "audio_cache"
TEMP_AUDIO_FILE = AUDIO_CACHE_DIR / "temp_pcm.wav" if AUDIO_CACHE_DIR.exists() else None

# Database files (if using SQLite later)
DATABASE_FILE = MEMORY_DIR / "settings.db"

# Model cache for local inference (Piper, Whisper, etc.)
MODEL_CACHE_DIR = ROOT_DIR / "models"
CACHE_ENABLED = False  # Set to True if you want automatic model downloads

# ==============================================================================
# ENVIRONMENT & SECURITY
# ==============================================================================

def load_env_vars() -> Dict[str, str]:
    """Loads environment variables, prioritizing local .env file over system env."""
    import dotenv
    
    env_dict = dict(os.environ)
    
    # Load from local .env if it exists (common in Bob's project root)
    env_path = ROOT_DIR / ".env"
    if env_path.exists():
        dotenv.load_dotenv(env_path)
        env_dict.update(dict(os.environ))
        
    return env_dict

# Placeholder for sensitive data (loaded at runtime, never hardcoded here)
API_KEYS: Dict[str, str] = {}  # Will be populated by load_env_vars or a secure vault

def get_api_key(provider_id: str) -> Optional[str]:
    """Safely retrieves an API key from environment variables."""
    return API_KEYS.get(provider_id)

# ==============================================================================
# PROVIDER CONFIGURATIONS
# ==============================================================================

MODELS = (
    "elevenlabs-v2", 
    "flash", 
    "turbo",
    "multilingual"
)

DEFAULT_MODEL = "flash"  # Fastest and multilingual by default for ElevenLabs style

class ElevenLabsTTS:
    """Configuration class wrapper for ElevenLabs TTS provider."""
    
    def __init__(self, cfg: dict):
        self.api_key = cfg.get("api_key")
        self.voice_id = cfg.get("voice_id", "default_en") # Fallback if empty
        self.model = cfg.get("model", DEFAULT_MODEL)
        self.stability = float(cfg.get("stability", 0.5))
        self.similarity_boost = float(cfg.get("similarity", 0.75))
        
        # Validation
        if not self.api_key:
            raise ValueError("ElevenLabs API key is required.")
            
    def get_params(self) -> Dict[str, Any]:
        """Returns the dictionary of parameters for the generation endpoint."""
        return {
            "text": None, # Injected dynamically
            "model_id": self.model,
            "voice_settings": {
                "stability": self.stability,
                "similarity_boost": self.similarity_boost,
                "style": 0.0 if not cfg.get("style") else cfg.get("style"), 
                "share_strength": True
            },
            "response_format": "mp3_44100_128"
        }

# ==============================================================================
# SYSTEM SETTINGS & PREFERENCES (Derived from Memory Snapshot)
# ==============================================================================

SYSTEM_PREFERENCES = {
    "language": "Swedish",
    "continuous_work_mode": True,
    "background_task_enabled": True,
    "max_concurrent_tasks": 4,
    "verbosity_level": "quiet", # Avoid chatter as per user preference
    "auto_save_memory": True,
    "heartbeat_interval_seconds": 60
}

def get_config_value(key: str, default: Any = None) -> Any:
    """Utility to safely access nested config values."""
    keys = key.split(".")
    current = SYSTEM_PREFERENCES
    
    for k in keys:
        if isinstance(current, dict):
            current = current.get(k, default)
        else:
            return default
            
    return current

# ==============================================================================
# INITIALIZATION HELPERS
# ==============================================================================

def validate_config() -> bool:
    """Performs basic sanity checks on the configuration."""
    # Check if directories exist or create them
    for dir_path in [ROOT_DIR, MEMORY_DIR, AUDIO_CACHE_DIR]:
        if not dir_path.exists():
            try:
                dir_path.mkdir(parents=True)
            except Exception as e:
                print(f"Warning: Could not create directory {dir_path}: {e}")
                
    return True

# Global initialization
validate_config()
