"""Logger utility - delegates to bob.utils.logger."""
import sys
from pathlib import Path

# Import from the actual logger implementation
sys.path.insert(0, str(Path(__file__).parent.parent.parent / 'bob' / 'utils'))

try:
    from bob.utils.logger import setup_logger, LogLevel, logger_func
except ImportError:
    # Fallback simple logger if bob.utils not available
    class Logger:
        @staticmethod
        def setup(level="INFO"):
            return Logger()
        
        @staticmethod
        def info(msg):
            print(f"[INFO] {msg}")
        
        @staticmethod
        def debug(msg):
            print(f"[DEBUG] {msg}")
        
        @staticmethod
        def warning(msg):
            print(f"[WARNING] {msg}")
    
    setup_logger = Logger.setup
    logger_func = lambda msg: Logger.info(msg)

# Re-export for convenience
Logger = Logger
LogLevel = [1, 2, 3]  # INFO, DEBUG, WARNING


def get_logger():
    """Get a configured logger instance."""
    from bob.utils.logger import setup_logger as real_setup
    return real_setup()
