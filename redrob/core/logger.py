"""
Enterprise Logging setup.

Features:
- Console & File logging
- Colored logs via custom ANSI formatter
- Rotating log files
- Structured JSON-like formatting for files
"""

import logging
from logging.handlers import RotatingFileHandler
import os
import sys
import json
from typing import Optional, Any, Dict

# ANSI escape codes for colors
class LogColors:
    RESET = "\033[0m"
    DEBUG = "\033[36m"     # Cyan
    INFO = "\033[32m"      # Green
    WARNING = "\033[33m"   # Yellow
    ERROR = "\033[31m"     # Red
    CRITICAL = "\033[1;31m" # Bold Red

class ColorFormatter(logging.Formatter):
    """Custom formatter adding colors to log levels for console output."""
    
    COLORS = {
        logging.DEBUG: LogColors.DEBUG,
        logging.INFO: LogColors.INFO,
        logging.WARNING: LogColors.WARNING,
        logging.ERROR: LogColors.ERROR,
        logging.CRITICAL: LogColors.CRITICAL,
    }

    def format(self, record: logging.LogRecord) -> str:
        log_color = self.COLORS.get(record.levelno, LogColors.RESET)
        format_str = f"{log_color}%(asctime)s - %(name)s - %(levelname)s - %(message)s{LogColors.RESET}"
        formatter = logging.Formatter(format_str)
        return formatter.format(record)

class JSONFormatter(logging.Formatter):
    """Custom formatter for structured JSON-like file logging."""
    
    def format(self, record: logging.LogRecord) -> str:
        log_record: Dict[str, Any] = {
            "timestamp": self.formatTime(record, self.datefmt),
            "logger": record.name,
            "level": record.levelname,
            "message": record.getMessage(),
            "module": record.module,
            "funcName": record.funcName,
            "lineNo": record.lineno,
        }
        if record.exc_info:
            log_record["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_record)

def setup_logger(
    name: str = "redrob",
    level: str = "INFO",
    log_file: Optional[str] = "logs/app.log",
    max_bytes: int = 10 * 1024 * 1024,  # 10 MB
    backup_count: int = 5
) -> logging.Logger:
    """
    Configures an enterprise-grade logger.
    
    Args:
        name: Logger name.
        level: Logging level (e.g., "INFO").
        log_file: Path to the log file.
        max_bytes: Maximum size of a log file before rotation.
        backup_count: Number of backup log files to keep.
        
    Returns:
        A configured logging.Logger instance.
    """
    logger = logging.getLogger(name)
    
    if logger.hasHandlers():
        return logger

    try:
        numeric_level = getattr(logging, level.upper())
    except AttributeError:
        numeric_level = logging.INFO
        
    logger.setLevel(numeric_level)

    # 1. Console Handler (Colored)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(ColorFormatter())
    logger.addHandler(console_handler)

    # 2. File Handler (Rotating & JSON structured)
    if log_file:
        os.makedirs(os.path.dirname(log_file) or ".", exist_ok=True)
        file_handler = RotatingFileHandler(
            log_file, maxBytes=max_bytes, backupCount=backup_count, encoding="utf-8"
        )
        file_handler.setFormatter(JSONFormatter())
        logger.addHandler(file_handler)

    return logger

# Singleton-like default logger
logger = setup_logger()
