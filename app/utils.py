"""
Utility functions for the AI-Powered Loan Underwriting System
Common helper functions for file handling, validation, and formatting
"""

import os
import json
import logging
import re
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime

from app.config import UPLOADS_DIR, ALLOWED_EXTENSIONS, MAX_FILE_SIZE

logger = logging.getLogger(__name__)


# =============================================================================
# FILE VALIDATION AND HANDLING
# =============================================================================

def validate_file(file_path: str) -> Dict[str, Any]:
    """
    Validate uploaded file for type, size, and existence
    
    Args:
        file_path: Path to the file to validate
        
    Returns:
        Dict containing validation result and error message if applicable
    """
    try:
        path = Path(file_path)
        
        # Check file extension
        if path.suffix.lower() not in ALLOWED_EXTENSIONS:
            return {
                "valid": False,
                "error": f"Unsupported file type: {path.suffix}"
            }
        
        # Check file size
        if path.stat().st_size > MAX_FILE_SIZE:
            return {
                "valid": False,
                "error": f"File too large: {path.name} ({path.stat().st_size} bytes)"
            }
        
        # Check if file exists
        if not path.exists():
            return {
                "valid": False,
                "error": f"File not found: {path.name}"
            }
        
        return {"valid": True, "file_path": str(path)}
        
    except Exception as e:
        logger.error(f"File validation error: {e}")
        return {"valid": False, "error": str(e)}


def ensure_uploads_directory() -> Path:
    """
    Ensure uploads directory exists
    
    Returns:
        Path to the uploads directory
    """
    UPLOADS_DIR.mkdir(exist_ok=True)
    return UPLOADS_DIR


def save_uploaded_file(file_content: bytes, filename: str) -> str:
    """
    Save uploaded file to disk
    
    Args:
        file_content: File content as bytes
        filename: Name of the file to save
        
    Returns:
        Path to the saved file
        
    Raises:
        Exception: If file saving fails
    """
    try:
        uploads_dir = ensure_uploads_directory()
        file_path = uploads_dir / filename
        
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        logger.info(f"File saved: {file_path}")
        return str(file_path)
        
    except Exception as e:
        logger.error(f"Error saving file {filename}: {e}")
        raise


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename for safe storage
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename safe for file system storage
    """
    # Remove or replace unsafe characters
    safe_filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # Limit length
    if len(safe_filename) > 255:
        name, ext = os.path.splitext(safe_filename)
        safe_filename = name[:255-len(ext)] + ext
    
    return safe_filename


def get_file_info(file_path: str) -> Dict[str, Any]:
    """
    Get file information including size, timestamps, etc.
    
    Args:
        file_path: Path to the file
        
    Returns:
        Dictionary containing file information
    """
    try:
        path = Path(file_path)
        stat = path.stat()
        
        return {
            "filename": path.name,
            "extension": path.suffix.lower(),
            "size_bytes": stat.st_size,
            "size_mb": round(stat.st_size / (1024 * 1024), 2),
            "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
            "modified": datetime.fromtimestamp(stat.st_mtime).isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting file info for {file_path}: {e}")
        return {}


def cleanup_old_files(directory: Path, max_age_hours: int = 24) -> int:
    """
    Clean up old files from directory
    
    Args:
        directory: Directory to clean
        max_age_hours: Maximum age of files in hours
        
    Returns:
        Number of files deleted
    """
    try:
        cutoff_time = datetime.now().timestamp() - (max_age_hours * 3600)
        deleted_count = 0
        
        for file_path in directory.glob("*"):
            if file_path.is_file() and file_path.stat().st_mtime < cutoff_time:
                file_path.unlink()
                deleted_count += 1
                logger.info(f"Deleted old file: {file_path}")
        
        return deleted_count
        
    except Exception as e:
        logger.error(f"Error cleaning up old files: {e}")
        return 0


# =============================================================================
# DATA PROCESSING AND FORMATTING
# =============================================================================

def parse_json_safely(json_string: str) -> Dict[str, Any]:
    """
    Safely parse JSON string
    
    Args:
        json_string: JSON string to parse
        
    Returns:
        Parsed dictionary or empty dict if parsing fails
    """
    try:
        if isinstance(json_string, str):
            return json.loads(json_string)
        elif isinstance(json_string, dict):
            return json_string
        else:
            return {}
    except (json.JSONDecodeError, TypeError) as e:
        logger.warning(f"JSON parsing error: {e}")
        return {}


def format_currency(amount: Optional[float]) -> str:
    """
    Format currency amount
    
    Args:
        amount: Amount to format
        
    Returns:
        Formatted currency string
    """
    if amount is None:
        return "N/A"
    return f"${amount:,.2f}"


def format_percentage(value: Optional[float]) -> str:
    """
    Format percentage value
    
    Args:
        value: Percentage value to format
        
    Returns:
        Formatted percentage string
    """
    if value is None:
        return "N/A"
    return f"{value:.1f}%"


def get_confidence_level(confidence_score: float) -> str:
    """
    Get confidence level based on score
    
    Args:
        confidence_score: Confidence score (0-1)
        
    Returns:
        Confidence level description
    """
    if confidence_score >= 0.9:
        return "Very High"
    elif confidence_score >= 0.7:
        return "High"
    elif confidence_score >= 0.5:
        return "Medium"
    elif confidence_score >= 0.3:
        return "Low"
    else:
        return "Very Low"


# =============================================================================
# FINANCIAL CALCULATIONS
# =============================================================================

def calculate_gds_ratio(monthly_payment: float, monthly_income: float) -> float:
    """
    Calculate Gross Debt Service ratio
    
    Args:
        monthly_payment: Monthly mortgage payment
        monthly_income: Monthly gross income
        
    Returns:
        GDS ratio as percentage
    """
    if monthly_income <= 0:
        return 0.0
    return (monthly_payment / monthly_income) * 100


def calculate_tds_ratio(monthly_payment: float, monthly_expenses: float, monthly_income: float) -> float:
    """
    Calculate Total Debt Service ratio
    
    Args:
        monthly_payment: Monthly mortgage payment
        monthly_expenses: Monthly expenses
        monthly_income: Monthly gross income
        
    Returns:
        TDS ratio as percentage
    """
    if monthly_income <= 0:
        return 0.0
    return ((monthly_payment + monthly_expenses) / monthly_income) * 100 