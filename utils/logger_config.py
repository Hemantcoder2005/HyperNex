import logging
import os
import sys
from datetime import datetime
from logging.handlers import RotatingFileHandler
import colorlog

# Create logs directory if it doesn't exist
os.makedirs("logs", exist_ok=True)

def get_log_directory():
    """Get the date-based log directory path"""
    date_str = datetime.now().strftime('%Y%m%d')
    log_dir = os.path.join("logs", date_str)
    os.makedirs(log_dir, exist_ok=True)
    return log_dir

class ColoredFileFormatter(logging.Formatter):
    """Custom formatter that adds ANSI color codes to log files"""
    def format(self, record):
        # Determine color based on log level
        if record.levelno == logging.DEBUG:
            color = '\033[36m'  # Cyan
        elif record.levelno == logging.INFO:
            color = '\033[32m'  # Green
        elif record.levelno == logging.WARNING:
            color = '\033[33m'  # Yellow
        elif record.levelno == logging.ERROR:
            color = '\033[31m'  # Red
        elif record.levelno == logging.CRITICAL:
            color = '\033[91m\033[47m'  # Red on white
        else:
            color = '\033[0m'  # Reset
        
        reset = '\033[0m'
        
        # Add colors before levelname
        levelname = record.levelname
        record.levelname = f"\033[{31 if record.levelno >= logging.ERROR else 33 if record.levelno >= logging.WARNING else 32}m{levelname}{reset}"
        
        # Call the parent formatter
        result = super().format(record)
        
        # Reset the levelname for next use
        record.levelname = levelname
        
        return result

def setup_logging(log_file_name="app.log"):
    """Setup colorful logging for both console and file
    
    Args:
        log_file_name: Name of the log file (e.g., 'main.log', 'server.log', 'workers.log')
    """
    
    # Get root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    
    # Clear any existing handlers
    root_logger.handlers = []
    
    # Get date-based log directory
    log_dir = get_log_directory()
    LOG_FILE = os.path.join(log_dir, log_file_name)
    
    # File handler with rotation
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    
    # File formatter with ANSI color codes
    file_formatter = ColoredFileFormatter(
        '%(asctime)s - %(name)-15s - %(levelname)-8s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_formatter)
    
    # Console handler with colors
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)
    
    # Colored console format
    console_formatter = colorlog.ColoredFormatter(
        '%(log_color)s%(asctime)s - %(name)-15s - %(levelname)-8s%(reset)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
        reset=True,
        log_colors={
            'DEBUG': 'cyan',
            'INFO': 'green',
            'WARNING': 'yellow',
            'ERROR': 'red',
            'CRITICAL': 'red,bg_white',
        },
        style='%'
    )
    console_handler.setFormatter(console_formatter)
    
    # Add both handlers
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
    
    # Removed initialization log to save space
    
    return root_logger

def get_logger(name):
    """Get a logger instance for a module"""
    return logging.getLogger(name)

