"""
Dynamic vendor module loader for Auto_Delete_Profile.

Loads vendor-specific deletion modules from the registry configuration.
"""

import importlib
import json
from pathlib import Path
from typing import Optional

from core.logger import get_logger

logger = get_logger(__name__)

REGISTRY_FILE = Path("core") / "vendor_employee_registry.json"


def load_vendor_module(vendor_name: str):
    """
    Load a vendor module dynamically based on registry configuration.
    
    Args:
        vendor_name: The name of the vendor as it appears in the registry
        
    Returns:
        The loaded module object
        
    Raises:
        ValueError: If vendor name is not found in registry
        ImportError: If the module cannot be imported
    """
    registry_path = Path(REGISTRY_FILE)
    
    if not registry_path.exists():
        raise FileNotFoundError(f"Vendor registry not found: {registry_path}")
    
    with open(registry_path, "r", encoding="utf-8") as f:
        registry = json.load(f)
    
    if vendor_name not in registry:
        available = list(registry.keys())
        raise ValueError(
            f"Vendor '{vendor_name}' not found in registry. "
            f"Available vendors: {available}"
        )
    
    module_path = registry[vendor_name]
    
    try:
        logger.info(f"Loading vendor module: {module_path} for '{vendor_name}'")
        module = importlib.import_module(module_path)
        logger.info(f"Successfully loaded vendor module: {module_path}")
        return module
    except ImportError as e:
        logger.error(f"Failed to import vendor module {module_path}: {e}")
        raise ImportError(f"Cannot import vendor module '{module_path}': {e}")


def get_available_vendors() -> list:
    """
    Get list of all available vendor names from the registry.
    
    Returns:
        List of vendor names (strings)
    """
    registry_path = Path(REGISTRY_FILE)
    
    if not registry_path.exists():
        logger.warning(f"Vendor registry not found: {registry_path}")
        return []
    
    try:
        with open(registry_path, "r", encoding="utf-8") as f:
            registry = json.load(f)
        vendor_names = list(registry.keys())
        logger.debug(f"Loaded {len(vendor_names)} vendors from registry")
        return vendor_names
    except (json.JSONDecodeError, IOError) as e:
        logger.error(f"Error reading vendor registry: {e}")
        return []
