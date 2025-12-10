"""
Employee offboarding orchestration engine.

Coordinates vendor-specific deletion and local profile removal operations.
"""

from typing import Callable, Dict, List, Optional

from core.logger import get_logger
from core.local_profile_delete import delete_local_profile
from core.vendor_employee_loader import load_vendor_module

logger = get_logger(__name__)


class OffboardingEngine:
    """
    Engine for processing employee offboarding operations.
    
    Coordinates vendor-specific employee deletion and local Windows profile
    removal for each employee in the provided list.
    """
    
    def __init__(self):
        """Initialize the offboarding engine."""
        self.logger = get_logger(__name__)
    
    def process_offboarding(
        self,
        vendor_name: str,
        employee_list: List[str],
        callback: Optional[Callable[[str], None]] = None
    ) -> List[Dict]:
        """
        Process offboarding for a list of employees.
        
        Args:
            vendor_name: Name of the vendor (must exist in registry)
            employee_list: List of employee usernames/IDs to offboard
            callback: Optional function to call with status messages during processing.
                     Should accept a single string parameter.
        
        Returns:
            List of result dictionaries, one per employee, with structure:
            {
                "employee": str,
                "vendor_status": dict,
                "profile_status": dict
            }
        """
        if not employee_list:
            self.logger.warning("Empty employee list provided for offboarding")
            return []
        
        results = []
        
        try:
            vendor_module = load_vendor_module(vendor_name)
        except (ValueError, ImportError, FileNotFoundError) as e:
            error_msg = f"Failed to load vendor module for '{vendor_name}': {e}"
            self.logger.error(error_msg)
            if callback:
                callback(error_msg)
            return []
        
        self.logger.info(
            f"Starting offboarding for vendor '{vendor_name}' with {len(employee_list)} employees"
        )
        if callback:
            callback(f"Starting offboarding for {len(employee_list)} employee(s)...")
        
        for employee in employee_list:
            employee = employee.strip()
            if not employee:
                continue
            
            self.logger.info(f"Processing offboarding for employee: {employee}")
            
            result = {
                "employee": employee,
                "vendor_status": {"success": False, "message": ""},
                "profile_status": {"success": False, "message": ""}
            }
            
            # Step 1: Vendor-specific deletion
            try:
                vendor_result = vendor_module.delete_employees([employee])
                
                # Handle different return types
                if isinstance(vendor_result, list) and vendor_result:
                    if isinstance(vendor_result[0], dict):
                        result["vendor_status"] = vendor_result[0]
                    else:
                        result["vendor_status"] = {
                            "success": True,
                            "message": f"Vendor processed employee: {employee}"
                        }
                else:
                    result["vendor_status"] = {
                        "success": True,
                        "message": f"Vendor deletion completed for: {employee}"
                    }
                
                self.logger.info(f"Vendor deletion completed for {employee}")
                if callback:
                    callback(f"✓ Vendor deletion completed for {employee}")
                
            except Exception as e:
                error_msg = f"Vendor deletion failed for {employee}: {e}"
                result["vendor_status"] = {
                    "success": False,
                    "message": error_msg
                }
                self.logger.error(error_msg, exc_info=True)
                if callback:
                    callback(f"✗ Vendor deletion failed for {employee}: {e}")
            
            # Step 2: Local profile deletion
            try:
                profile_result = delete_local_profile(employee)
                result["profile_status"] = profile_result
                
                if profile_result["success"]:
                    self.logger.info(f"Profile deletion completed for {employee}")
                    if callback:
                        callback(f"✓ Profile deletion completed for {employee}")
                else:
                    self.logger.warning(
                        f"Profile deletion failed for {employee}: {profile_result['message']}"
                    )
                    if callback:
                        callback(f"✗ Profile deletion failed for {employee}")
                
            except Exception as e:
                error_msg = f"Profile deletion error for {employee}: {e}"
                result["profile_status"] = {
                    "success": False,
                    "message": error_msg,
                    "path": f"C:\\Users\\{employee}"
                }
                self.logger.error(error_msg, exc_info=True)
                if callback:
                    callback(f"✗ Profile deletion error for {employee}")
            
            results.append(result)
        
        completed = sum(1 for r in results if r["vendor_status"]["success"] and r["profile_status"]["success"])
        self.logger.info(f"Offboarding completed: {completed}/{len(results)} employees fully processed")
        if callback:
            callback(f"\nOffboarding completed: {completed}/{len(results)} employees fully processed")
        
        return results
