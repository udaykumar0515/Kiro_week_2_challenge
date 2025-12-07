"""
Utility Functions Module

Common utility functions used across the application.
"""

import os
import shutil
import hashlib
from pathlib import Path
from typing import Dict, Optional


# ANSI color codes for terminal output
class Colors:
    """ANSI color codes for colored terminal output."""
    RESET = '\033[0m'
    BOLD = '\033[1m'
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'


def log_info(message: str):
    """Print info message in blue."""
    print(f"{Colors.BLUE}ℹ {message}{Colors.RESET}")


def log_success(message: str):
    """Print success message in green."""
    print(f"{Colors.GREEN}{message}{Colors.RESET}")


def log_warning(message: str):
    """Print warning message in yellow."""
    print(f"{Colors.YELLOW}⚠ {message}{Colors.RESET}")


def log_error(message: str):
    """Print error message in red."""
    print(f"{Colors.RED}✗ {message}{Colors.RESET}")


def hash_file(file_path: str, algorithm: str = 'sha256') -> str:
    """
    Calculate hash of a file.
    
    Args:
        file_path: Path to file
        algorithm: Hash algorithm to use (default: sha256)
        
    Returns:
        Hexadecimal hash string
    """
    hash_func = hashlib.new(algorithm)
    
    try:
        with open(file_path, 'rb') as f:
            # Read file in chunks for memory efficiency
            for chunk in iter(lambda: f.read(8192), b''):
                hash_func.update(chunk)
        return hash_func.hexdigest()
    except Exception as e:
        log_error(f"Failed to hash file {file_path}: {str(e)}")
        return ""


def safe_move(source: str, destination: str, overwrite: bool = False) -> bool:
    """
    Safely move a file from source to destination.
    
    Args:
        source: Source file path
        destination: Destination file path
        overwrite: Whether to overwrite if destination exists
        
    Returns:
        True if successful, False otherwise
    """
    try:
        source_path = Path(source)
        dest_path = Path(destination)
        
        # Check if source exists
        if not source_path.exists():
            log_error(f"Source file does not exist: {source}")
            return False
        
        # Check if destination exists
        if dest_path.exists() and not overwrite:
            log_error(f"Destination already exists: {destination}")
            return False
        
        # Create destination directory if needed
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Perform the move
        shutil.move(str(source_path), str(dest_path))
        return True
        
    except PermissionError:
        log_error(f"Permission denied: {source}")
        return False
    except Exception as e:
        log_error(f"Failed to move file: {str(e)}")
        return False


def get_category(extension: str, categories: Dict) -> str:
    """
    Determine file category based on extension.
    
    Args:
        extension: File extension (with or without dot)
        categories: Categories dictionary from config
        
    Returns:
        Category name
    """
    # Normalize extension
    if not extension:
        return "Others"
    
    ext = extension.lower()
    if not ext.startswith('.'):
        ext = '.' + ext
    
    # Search for category
    for category_name, category_info in categories.items():
        if ext in category_info.get('extensions', []):
            return category_name
    
    return "Others"


def format_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        Formatted size string
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"


def is_valid_filename(filename: str, max_length: int = 255) -> bool:
    """
    Check if filename is valid.
    
    Args:
        filename: Filename to validate
        max_length: Maximum allowed length
        
    Returns:
        True if valid, False otherwise
    """
    if not filename or len(filename) > max_length:
        return False
    
    # Check for invalid characters (Windows)
    invalid_chars = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
    for char in invalid_chars:
        if char in filename:
            return False
    
    # Check for reserved names (Windows)
    reserved_names = [
        'CON', 'PRN', 'AUX', 'NUL',
        'COM1', 'COM2', 'COM3', 'COM4', 'COM5', 'COM6', 'COM7', 'COM8', 'COM9',
        'LPT1', 'LPT2', 'LPT3', 'LPT4', 'LPT5', 'LPT6', 'LPT7', 'LPT8', 'LPT9'
    ]
    
    name_without_ext = Path(filename).stem.upper()
    if name_without_ext in reserved_names:
        return False
    
    return True


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename by removing/replacing invalid characters.
    
    Args:
        filename: Filename to sanitize
        
    Returns:
        Sanitized filename
    """
    # Replace invalid characters with underscore
    invalid_chars = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
    sanitized = filename
    
    for char in invalid_chars:
        sanitized = sanitized.replace(char, '_')
    
    # Remove leading/trailing spaces and dots
    sanitized = sanitized.strip('. ')
    
    # Ensure not empty
    if not sanitized:
        sanitized = 'unnamed'
    
    return sanitized


def confirm_action(message: str) -> bool:
    """
    Ask user for confirmation.
    
    Args:
        message: Confirmation message
        
    Returns:
        True if confirmed, False otherwise
    """
    response = input(f"{Colors.YELLOW}{message} (y/n): {Colors.RESET}").lower().strip()
    return response in ['y', 'yes']


def print_separator(char: str = "=", length: int = 80):
    """Print a separator line."""
    print(char * length)


def print_header(title: str, width: int = 80):
    """Print a formatted header."""
    print_separator("=", width)
    padding = (width - len(title) - 2) // 2
    print(f"{' ' * padding}{Colors.BOLD}{title}{Colors.RESET}")
    print_separator("=", width)
