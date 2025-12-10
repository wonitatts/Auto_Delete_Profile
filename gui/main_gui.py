"""
Main GUI application for Auto_Delete_Profile.

Provides a Tkinter-based interface for employee offboarding operations.
"""

import threading
import tkinter as tk
from datetime import datetime
from tkinter import ttk
from typing import Optional

from core.employee_offboarding_engine import OffboardingEngine
from core.logger import get_logger
from core.vendor_employee_loader import get_available_vendors

logger = get_logger(__name__)


class OffboardingGUI:
    """
    Main GUI window for employee offboarding operations.
    
    Provides interface for vendor selection, employee input, and
    real-time status display during offboarding operations.
    """
    
    def __init__(self, root: tk.Tk):
        """
        Initialize the GUI window.
        
        Args:
            root: Tkinter root window instance
        """
        self.root = root
        self.root.title("Auto Delete Profile - Employee Offboarding")
        self.root.geometry("700x550")
        
        # Center window on screen
        self.center_window()
        
        self.engine = OffboardingEngine()
        self.is_processing = False
        
        self.build_ui()
        
        logger.info("GUI initialized and displayed")
    
    def center_window(self):
        """Center the window on the screen."""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
    
    def build_ui(self):
        """Build all GUI components."""
        # Vendor selection
        vendor_frame = tk.Frame(self.root)
        vendor_frame.pack(pady=10, padx=20, fill=tk.X)
        
        tk.Label(
            vendor_frame,
            text="Select Vendor:",
            font=("Arial", 12, "bold")
        ).pack(anchor=tk.W)
        
        self.vendor_var = tk.StringVar()
        vendor_names = get_available_vendors()
        
        if not vendor_names:
            tk.Label(
                vendor_frame,
                text="Error: No vendors found in registry.",
                font=("Arial", 11),
                fg="red"
            ).pack(anchor=tk.W)
            self.vendor_var.set("")
        else:
            self.vendor_combo = ttk.Combobox(
                vendor_frame,
                textvariable=self.vendor_var,
                values=vendor_names,
                state="readonly",
                width=50
            )
            self.vendor_combo.pack(anchor=tk.W, pady=5)
            self.vendor_combo.current(0)
        
        # Employee input
        employee_frame = tk.Frame(self.root)
        employee_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        tk.Label(
            employee_frame,
            text="Enter Employee Usernames or IDs (one per line):",
            font=("Arial", 12)
        ).pack(anchor=tk.W)
        
        employee_input_frame = tk.Frame(employee_frame)
        employee_input_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.employee_text = tk.Text(employee_input_frame, height=10, wrap=tk.WORD)
        scrollbar_input = tk.Scrollbar(employee_input_frame, orient=tk.VERTICAL, command=self.employee_text.yview)
        self.employee_text.configure(yscrollcommand=scrollbar_input.set)
        
        self.employee_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_input.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Button frame
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)
        
        self.run_button = tk.Button(
            button_frame,
            text="Run Offboarding",
            command=self.start_offboarding,
            bg="#1f6feb",
            fg="white",
            font=("Arial", 12),
            width=20,
            padx=10,
            pady=5
        )
        self.run_button.pack(side=tk.LEFT, padx=5)
        
        self.clear_button = tk.Button(
            button_frame,
            text="Clear Output",
            command=self.clear_output,
            bg="#6e7681",
            fg="white",
            font=("Arial", 11),
            width=15,
            padx=10,
            pady=5
        )
        self.clear_button.pack(side=tk.LEFT, padx=5)
        
        # Output console
        output_frame = tk.Frame(self.root)
        output_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        tk.Label(
            output_frame,
            text="Output:",
            font=("Arial", 12, "bold")
        ).pack(anchor=tk.W)
        
        output_text_frame = tk.Frame(output_frame)
        output_text_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.output_text = tk.Text(
            output_text_frame,
            height=12,
            wrap=tk.WORD,
            state=tk.DISABLED,
            bg="#f6f8fa",
            font=("Consolas", 10)
        )
        scrollbar_output = tk.Scrollbar(
            output_text_frame,
            orient=tk.VERTICAL,
            command=self.output_text.yview
        )
        self.output_text.configure(yscrollcommand=scrollbar_output.set)
        
        self.output_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_output.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.append_output("Application ready. Select a vendor and enter employee IDs.")
    
    def append_output(self, message: str):
        """
        Append a message to the output console.
        
        Args:
            message: Message text to append
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {message}\n"
        
        self.output_text.config(state=tk.NORMAL)
        self.output_text.insert(tk.END, formatted_message)
        self.output_text.see(tk.END)
        self.output_text.config(state=tk.DISABLED)
    
    def clear_output(self):
        """Clear the output console."""
        self.output_text.config(state=tk.NORMAL)
        self.output_text.delete(1.0, tk.END)
        self.output_text.config(state=tk.DISABLED)
        self.append_output("Output cleared.")
    
    def start_offboarding(self):
        """Start the offboarding process in a separate thread."""
        if self.is_processing:
            return
        
        vendor_name = self.vendor_var.get().strip()
        if not vendor_name:
            self.append_output("Error: Please select a vendor.")
            return
        
        employee_input = self.employee_text.get(1.0, tk.END).strip()
        if not employee_input:
            self.append_output("Error: Please enter at least one employee ID.")
            return
        
        # Parse employee list
        employees = [
            emp.strip() for emp in employee_input.split("\n")
            if emp.strip()
        ]
        
        if not employees:
            self.append_output("Error: No valid employee IDs found.")
            return
        
        self.append_output(f"\n{'='*60}")
        self.append_output(f"Starting offboarding for vendor: {vendor_name}")
        self.append_output(f"Employees to process: {len(employees)}")
        self.append_output(f"{'='*60}\n")
        
        # Disable button during processing
        self.run_button.config(state=tk.DISABLED, text="Processing...")
        self.is_processing = True
        
        # Run in separate thread to prevent GUI freeze
        thread = threading.Thread(
            target=self.run_offboarding,
            args=(vendor_name, employees),
            daemon=True
        )
        thread.start()
    
    def run_offboarding(self, vendor_name: str, employee_list: list):
        """
        Execute offboarding operations.
        
        Args:
            vendor_name: Name of the vendor
            employee_list: List of employee identifiers
        """
        def status_callback(message: str):
            """Callback for status updates from the engine."""
            self.root.after(0, lambda: self.append_output(message))
        
        try:
            results = self.engine.process_offboarding(
                vendor_name,
                employee_list,
                callback=status_callback
            )
            
            # Display summary
            self.root.after(0, lambda: self.append_output(f"\n{'='*60}"))
            self.root.after(0, lambda: self.append_output("Offboarding Summary:"))
            
            for result in results:
                emp = result["employee"]
                vendor_ok = result["vendor_status"]["success"]
                profile_ok = result["profile_status"]["success"]
                
                status = "✓ Complete" if (vendor_ok and profile_ok) else "✗ Partial/Failed"
                self.root.after(0, lambda e=emp, s=status: self.append_output(f"  {e}: {s}"))
            
            self.root.after(0, lambda: self.append_output(f"{'='*60}\n"))
            
        except Exception as e:
            error_msg = f"Critical error during offboarding: {e}"
            logger.error(error_msg, exc_info=True)
            self.root.after(0, lambda: self.append_output(f"\n✗ {error_msg}\n"))
        
        finally:
            # Re-enable button
            self.root.after(0, lambda: self.run_button.config(state=tk.NORMAL, text="Run Offboarding"))
            self.root.after(0, lambda: setattr(self, 'is_processing', False))


def launch_gui():
    """
    Launch the main GUI application.
    
    Creates and displays the Tkinter window for employee offboarding operations.
    """
    root = tk.Tk()
    app = OffboardingGUI(root)
    root.mainloop()
