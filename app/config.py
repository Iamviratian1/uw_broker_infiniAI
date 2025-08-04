"""
Configuration settings for the AI-Powered Loan Underwriting System
Centralized configuration management for all application settings
"""

import os
from pathlib import Path
from typing import List

# Base directory
BASE_DIR = Path(__file__).parent.parent

# =============================================================================
# UPLOAD SETTINGS
# =============================================================================
UPLOADS_DIR = BASE_DIR / "uploads"
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_EXTENSIONS = {'.pdf', '.docx', '.jpg', '.jpeg', '.png'}

# =============================================================================
# DATABASE SETTINGS
# =============================================================================
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./loan_underwriting.db")

# =============================================================================
# OPENAI SETTINGS
# =============================================================================
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4")
OPENAI_TEMPERATURE = float(os.getenv("OPENAI_TEMPERATURE", "0.1"))

# =============================================================================
# LANGCHAIN SETTINGS
# =============================================================================
LANGCHAIN_TRACING_V2 = os.getenv("LANGCHAIN_TRACING_V2", "false").lower() == "true"
LANGCHAIN_ENDPOINT = os.getenv("LANGCHAIN_ENDPOINT", "https://api.smith.langchain.com")

# =============================================================================
# UNDERWRITING RULES
# =============================================================================
MIN_CREDIT_SCORE = 680
MAX_GDS_RATIO = 39.0
MAX_TDS_RATIO = 44.0
MIN_ANNUAL_INCOME = 30000

# =============================================================================
# LOGGING SETTINGS
# =============================================================================
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# =============================================================================
# API SETTINGS
# =============================================================================
API_TITLE = "AI-Powered Loan Underwriting API"
API_VERSION = "2.0.0"
API_DESCRIPTION = "Optimized loan underwriting system using LangChain orchestration"

# =============================================================================
# CORS SETTINGS
# =============================================================================
CORS_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:8000",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:8000",
]

# =============================================================================
# PAGINATION SETTINGS
# =============================================================================
DEFAULT_PAGE_SIZE = 100
MAX_PAGE_SIZE = 1000 