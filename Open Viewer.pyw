"""Double-click to open the Sculta viewer, with no console window."""
import runpy
import sys
from pathlib import Path

try:
    runpy.run_path(str(Path(__file__).with_name("view.py")), run_name="__main__")
except (Exception, SystemExit) as error:
    if str(error) not in ("", "0", "None"):
        from tkinter import messagebox
        messagebox.showerror("Sculta viewer", str(error))
