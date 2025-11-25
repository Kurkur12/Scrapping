"""
Global Configuration - Load from .env
Best practice: centralized config with environment variables
"""
import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# ============================================================================
# DATABASE CONFIGURATION
# ============================================================================
DB_USER = os.getenv('DB_USER', 'root')
DB_PASSWORD = os.getenv('DB_PASSWORD', '')
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = os.getenv('DB_PORT', '3306')
DB_NAME = os.getenv('DB_NAME', 'scraping_db')

# Build database URL
DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = os.getenv('LOG_FILE', 'logs/app.log')

# ============================================================================
# API & REQUEST CONFIGURATION
# ============================================================================
REQUEST_TIMEOUT = int(os.getenv('REQUEST_TIMEOUT', '10'))
MAX_RETRIES = int(os.getenv('MAX_RETRIES', '3'))

# ============================================================================
# DEBUG MODE
# ============================================================================
DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'

# ============================================================================
# TWITTER CREDENTIALS (Optional - for scraping authentication)
# ============================================================================
TWITTER_USERNAME = os.getenv('TWITTER_USERNAME', '')
TWITTER_PASSWORD = os.getenv('TWITTER_PASSWORD', '')
TWITTER_BEARER_TOKEN = os.getenv('TWITTER_BEARER_TOKEN', '')

# Twitter authentication tokens (explicit cookie-based auth)
# Store these in local .env only - DO NOT commit
TWITTER_AUTH_TOKEN = os.getenv('TWITTER_AUTH_TOKEN', '')
TWITTER_CT0 = os.getenv('TWITTER_CT0', '')
