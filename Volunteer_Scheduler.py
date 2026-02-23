import subprocess
import sys
import os
import tkinter as tk

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PYTHON = sys.executable

API_FILE = os.path.join(BASE_DIR, "api.py")
ADMIN_GUI = os.path.join(BASE_DIR, "admin_gui.py")
VOL_GUI = os.path.join(BASE_DIR, "volunteer_gui.py")
DB_SETUP = os.path.join(BASE_DIR, "db_setup.py")


class Launcher(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Volunteer Scheduler Launcher")

        # Automatically initialize database
        subprocess.Popen([PYTHON, DB_SETUP], cwd=BASE_DIR).wait()

        # Automatically start API server
        self.api_process = subprocess.Popen([PYTHON, API_FILE], cwd=BASE_DIR)

        tk.Label(self, text="Volunteer Scheduler", font=("Arial", 18, "bold")).pack(pady=15)

        tk.Button(self, text="Admin Login", width=25, command=self.start_admin_gui).pack(pady=5)
        tk.Button(self, text="Volunteer Login", width=25, command=self.start_volunteer_gui).pack(pady=5)

        tk.Button(self, text="Exit", width=25, command=self.close_all).pack(pady=15)

    def start_admin_gui(self):
        subprocess.Popen([PYTHON, ADMIN_GUI], cwd=BASE_DIR)

    def start_volunteer_gui(self):
        subprocess.Popen([PYTHON, VOL_GUI], cwd=BASE_DIR)

    def close_all(self):
        if self.api_process:
            self.api_process.terminate()
        self.destroy()


if __name__ == "__main__":
    app = Launcher()
    app.mainloop()