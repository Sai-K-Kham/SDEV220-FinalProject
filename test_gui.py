import pyautogui
import time
import subprocess
import os
import pytest

LAUNCHER = os.path.join(os.path.dirname(__file__), "volunteer_scheduler.py")

def test_launcher_opens():
    process = subprocess.Popen(["python", LAUNCHER])
    time.sleep(3)

    window = pyautogui.getWindowsWithTitle("Volunteer Scheduler Launcher")
    assert len(window) > 0, "Launcher window did not open"

    process.terminate()

def test_volunteer_login_window():
    process = subprocess.Popen(["python", LAUNCHER])
    time.sleep(3)

    pyautogui.click(200, 200)  # Adjust coordinates for your system
    time.sleep(2)

    window = pyautogui.getWindowsWithTitle("Volunteer Login")
    assert len(window) > 0, "Volunteer Login window did not open"

    process.terminate()

def test_admin_login_window():
    process = subprocess.Popen(["python", LAUNCHER])
    time.sleep(3)

    pyautogui.click(200, 260)  # Adjust coordinates for your system
    time.sleep(2)

    window = pyautogui.getWindowsWithTitle("Admin Login")
    assert len(window) > 0, "Admin Login window did not open"

    process.terminate()