"""Logging utility - centralized logger setup"""
import logging
import os
from config import LOG_LEVEL, LOG_FILE

# Buat folder logs jika belum ada
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

# Setup root logger configuration
root_logger = logging.getLogger()
root_logger.setLevel(getattr(logging, LOG_LEVEL))

# File handler (ensure UTF-8)
import io
file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
file_handler.setLevel(getattr(logging, LOG_LEVEL))

# Console handler: wrap stdout buffer with UTF-8 writer to avoid
# UnicodeEncodeError on Windows consoles that use cp1252
import sys
try:
    stream = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
except Exception:
    stream = sys.stdout
console_handler = logging.StreamHandler(stream)
console_handler.setLevel(getattr(logging, LOG_LEVEL))

# Formatter
formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
file_handler.setFormatter(formatter)
console_handler.setFormatter(formatter)

# Add handlers to root logger
if not root_logger.handlers:
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)

def get_logger(name):
    """Get logger instance for a module"""
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, LOG_LEVEL))
    return logger
