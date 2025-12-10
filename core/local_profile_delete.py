"""
Windows local user profile deletion module.

Handles safe deletion of user profile directories from C:\\Users\\<username>.
"""

import os
import shutil
from typing import Dict
from pathlib import Path

from core.logger import get_logger

logger = get_logger(__name__)


def delete_local_profile(username: str) -> Dict[str, str]:
    """
    Delete a Windows local user profile directory.
    
    Args:
        username: The username of the employee whose profile should be deleted.
                 The profile path will be C:\\Users\\<username>
        
    Returns:
        Dictionary with keys:
            - success (bool): Whether deletion was successful
            - message (str): Descriptive message about the operation
            - path (str): The full path that was attempted
    """
    profile_path = Path("C:\\Users") / username
    
    result = {
        "success": False,
        "message": "",
        "path": str(profile_path)
    }
    
    # Check if profile directory exists
    if not profile_path.exists():
        result["message"] = f"Profile directory does not exist: {profile_path}"
        logger.info(result["message"])
        return result
    
    if not profile_path.is_dir():
        result["message"] = f"Path exists but is not a directory: {profile_path}"
        logger.warning(result["message"])
        return result
    
    def handle_rmtree_error(func, path, exc_info):
        """Handle errors during shutil.rmtree deletion."""
        logger.error(f"Error deleting {path}: {exc_info[1]}")
    
    try:
        logger.info(f"Attempting to delete local profile: {profile_path}")
        shutil.rmtree(profile_path, onerror=handle_rmtree_error)
        result["success"] = True
        result["message"] = f"Successfully deleted local profile: {profile_path}"
        logger.info(result["message"])
        return result
        
    except PermissionError as e:
        result["message"] = f"Permission denied: Profile may be in use or require administrator privileges. Error: {e}"
        logger.error(result["message"])
        return result
        
    except FileNotFoundError:
        # Profile was already deleted
        result["success"] = True
        result["message"] = f"Profile directory not found (may have been already deleted): {profile_path}"
        logger.info(result["message"])
        return result
        
    except OSError as e:
        result["message"] = f"OS error during deletion: {e}"
        logger.error(result["message"])
        return result
        
    except Exception as e:
        result["message"] = f"Unexpected error deleting profile: {e}"
        logger.error(result["message"], exc_info=True)
        return result
