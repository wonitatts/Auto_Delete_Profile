"""
Template for creating new vendor employee deletion modules.

To create a new vendor module:
1. Copy this file to vendors/your_vendor_name.py
2. Replace 'VENDOR TEMPLATE' with your vendor name
3. Implement the delete_employees function with your vendor's API or deletion logic
4. Add your vendor to core/vendor_employee_registry.json
"""

from typing import Dict, List

from core.logger import get_logger

logger = get_logger(__name__)


def delete_employees(employee_list: List[str]) -> List[Dict]:
    """
    Delete employees from vendor system.
    
    This is a template function. Replace the placeholder logic with your
    vendor-specific implementation (API calls, database operations, etc.).
    
    Args:
        employee_list: List of employee identifiers (usernames, IDs, etc.)
        
    Returns:
        List of result dictionaries, one per employee:
        {
            "employee": str,
            "success": bool,
            "message": str
        }
    """
    results = []
    
    for emp in employee_list:
        logger.info(f"[VENDOR TEMPLATE] Processing removal: {emp}")
        
        # ============================================================
        # ADD YOUR VENDOR-SPECIFIC DELETION LOGIC HERE
        # ============================================================
        # Example API call:
        #     response = vendor_api.delete_employee(emp)
        #     success = response.status_code == 200
        #
        # Example database operation:
        #     cursor.execute("DELETE FROM employees WHERE id = ?", (emp,))
        #     success = cursor.rowcount > 0
        #
        # Example file operation:
        #     os.remove(f"/path/to/employee/{emp}.txt")
        #     success = True
        # ============================================================
        
        result = {
            "employee": emp,
            "success": True,
            "message": f"Processed removal for employee: {emp}"
        }
        
        results.append(result)
    
    logger.info(f"[VENDOR TEMPLATE] Completed processing {len(results)} employee(s)")
    return results
