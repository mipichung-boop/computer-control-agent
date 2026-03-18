"""
Zoom Controller
Handles Zoom meeting automation
"""

import subprocess
import time
import pyautogui
from typing import Dict
import win32gui
import win32con


class ZoomController:
    """Controller for Zoom automation"""

    def __init__(self):
        self.zoom_exe = r"C:\\Users\\ming6\\AppData\\Roaming\\Zoom\\bin\\Zoom.exe"

    def is_zoom_running(self) -> bool:
        """Check if Zoom is running"""
        import psutil

        for proc in psutil.process_iter(["pid", "name"]):
            try:
                if "zoom" in proc.info["name"].lower():
                    return True
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        return False

    def open_zoom(self) -> Dict:
        """Open Zoom application"""
        try:
            if not self.is_zoom_running():
                subprocess.Popen([self.zoom_exe], shell=True)
                time.sleep(3)  # Wait for Zoom to open
            return {"success": True, "message": "Zoom opened"}
        except Exception as e:
            return {"success": False, "message": f"Failed to open Zoom: {str(e)}"}

    def join_meeting(self, meeting_id: str, password: str = "") -> Dict:
        """
        Join a Zoom meeting with ID and password

        Args:
            meeting_id: Meeting ID
            password: Meeting password (optional)
        """
        try:
            # Make sure Zoom is open
            if not self.is_zoom_running():
                result = self.open_zoom()
                if not result["success"]:
                    return result

            # Focus Zoom window
            zoom_hwnd = self._find_zoom_window()
            if zoom_hwnd:
                win32gui.ShowWindow(zoom_hwnd, win32con.SW_RESTORE)
                win32gui.SetForegroundWindow(zoom_hwnd)
                time.sleep(1)

            # Click "Join" button
            # This requires screenshot analysis to find the button
            # For now, use keyboard shortcuts
            pyautogui.keyDown("ctrl")
            pyautogui.keyDown("j")
            pyautogui.keyUp("j")
            pyautogui.keyUp("ctrl")

            time.sleep(2)

            # Type meeting ID
            pyautogui.typewrite(meeting_id, interval=0.01)
            time.sleep(0.5)

            # Press Tab to move to name field (skip) or password
            pyautogui.keyDown("tab")
            pyautogui.keyUp("tab")
            time.sleep(0.5)

            # Press Tab again to skip name
            pyautogui.keyDown("tab")
            pyautogui.keyUp("tab")
            time.sleep(0.5)

            # Press Enter to join
            pyautogui.keyDown("return")
            pyautogui.keyUp("return")

            # Wait for password prompt or join
            time.sleep(3)

            # If password provided, try to enter it
            if password:
                pyautogui.typewrite(password, interval=0.01)
                time.sleep(0.5)
                pyautogui.keyDown("return")
                pyautogui.keyUp("return")

            # Wait to join meeting
            time.sleep(5)

            return {
                "success": True,
                "message": f"Joined meeting {meeting_id}. Opening chat...",
                "meeting_id": meeting_id,
            }
        except Exception as e:
            return {"success": False, "message": f"Failed to join meeting: {str(e)}"}

    def open_chat(self) -> Dict:
        """Open Zoom chat window"""
        try:
            # Focus Zoom meeting window
            zoom_hwnd = self._find_zoom_window()
            if not zoom_hwnd:
                return {"success": False, "message": "Zoom meeting window not found"}

            win32gui.ShowWindow(zoom_hwnd, win32con.SW_RESTORE)
            win32gui.SetForegroundWindow(zoom_hwnd)
            time.sleep(1)

            # Use Alt+H shortcut to open chat
            pyautogui.keyDown("alt")
            pyautogui.keyDown("h")
            pyautogui.keyUp("h")
            pyautogui.keyUp("alt")

            return {"success": True, "message": "Chat opened"}
        except Exception as e:
            return {"success": False, "message": f"Failed to open chat: {str(e)}"}

    def _find_zoom_window(self):
        """Find Zoom window handle"""

        def callback(hwnd, extra):
            if win32gui.IsWindowVisible(hwnd):
                title = win32gui.GetWindowText(hwnd)
                if "Zoom" in title and "Meeting" in title:
                    extra.append(hwnd)
            return True

        windows = []
        win32gui.EnumWindows(callback, windows)
        return windows[0] if windows else None


# Global instance
zoom_controller = ZoomController()
