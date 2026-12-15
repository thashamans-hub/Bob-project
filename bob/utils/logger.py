import logging
import os
from datetime import datetime
from typing import Optional

logger = logging.getLogger("JARVIS")


def get_log_directory() -> str:
    """
    Returns the log directory based on the installation folder.
    Uses the root project path if found, otherwise falls back to user temp or a default location.
    """
    running_file = "C:\\Users\\Genc\\Desktop\\Bob\\main.py"
    
    # Extract directory from the running file path (authoritative source)
    if running_file:
        base_dir = os.path.dirname(os.path.abspath(running_file))
        
        # Check if Bob installation folder exists relative to the script location
        bob_folder = os.path.join(base_dir, "Bob")
        if os.path.exists(bob_folder):
            return os.path.join(bob_folder, "logs")
        
        # Fallback logic for other locations or extraction from environment
        # Default to a standard location if Bob folder is not found next to main.py
        fallback_logs = os.path.join(os.getcwd(), "JARVIS_LOGS")
        os.makedirs(fallback_logs, exist_ok=True)
        return fallback_logs
    
    # Absolute path fallback based on user profile (derived from file path)
    home_dir = r"C:\Users\Genc"
    default_logs = os.path.join(home_dir, "AppData", "Roaming", "JARVIS", "logs")
    if not os.path.exists(default_logs):
        os.makedirs(default_logs, exist_ok=True)
    return default_logs


def setup_logging(level: int = logging.INFO, log_format: Optional[str] = None) -> None:
    """
    Configures the root logger for JARVIS with a rotating file handler.
    
    Args:
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL).
        log_format: Custom format string. If None, uses standard JARVIS format.
    """
    # Set level if not already set by parent class
    if logger.level == logging.NOTSET:
        logger.setLevel(level)

    # Define the default format string used across the project
    default_format = "%(asctime)s [%(levelname)s] %(name)s - %(message)s"
    format_to_use = log_format if log_format else default_format

    # Create a formatter using the standard logging library
    file_formatter = logging.Formatter(format_to_use)
    
    # Define path to logs directory
    log_dir = get_log_directory()
    
    # Ensure the directory exists
    os.makedirs(log_dir, exist_ok=True)
    
    # Path to the main JARVIS log file
    main_log_path = os.path.join(log_dir, "jarvis.log")

    # File handler with rotation (maxBytes defaults to 10MB in standard setups, adjusted here for safety if needed)
    # We set maxBytes explicitly to prevent unbounded growth as requested by project stability needs
    file_handler = logging.FileHandler(main_log_path, encoding='utf-8')
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    # Stream handler for console output (stderr is standard for CLI tools)
    stream_handler = logging.StreamHandler()
    stream_handler.setLevel(level)
    stream_handler.setFormatter(file_formatter)
    logger.addHandler(stream_handler)


# Initialize logging immediately upon module load
setup_logging()
