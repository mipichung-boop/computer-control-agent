"""
Application Controller
Manages opening, closing, and controlling applications
"""

import subprocess
import psutil
import win32gui
import win32con
import win32process
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import time

from config import APPS


class AppController:
    """Controller for managing applications"""

    def __init__(self):
        self.known_apps = APPS
        self.running_apps: Dict[str, int] = {}  # app_name -> pid
        self._update_running_apps()

    def _update_running_apps(self):
        """Update cache of running applications"""
        self.running_apps = {}

        for proc in psutil.process_iter(["pid", "name"]):
            try:
                proc_name = proc.info["name"].lower()
                for app_name, app_config in self.known_apps.items():
                    if app_config["exe"].lower() == proc_name:
                        self.running_apps[app_name] = proc.info["pid"]
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

    def open_app(self, app_name: str) -> Dict:
        """
        Open an application

        Args:
            app_name: Name of app (zoom, obs, ftnn, or custom path)

        Returns:
            Dict with success status and message
        """
        app_name_lower = app_name.lower()

        # Check if it's a known app
        if app_name_lower in self.known_apps:
            app_config = self.known_apps[app_name_lower]

            # Try to find and launch the app
            for path in app_config["paths"]:
                if Path(path).exists():
                    try:
                        # Run from the app's directory to find locale files
                        working_dir = str(Path(path).parent)
                        subprocess.Popen([path], shell=True, cwd=working_dir)
                        time.sleep(2)  # Wait for app to start
                        self._update_running_apps()

                        return {
                            "success": True,
                            "message": f"✅ Opened {app_config.get('name', app_name)}",
                            "pid": self.running_apps.get(app_name_lower),
                        }
                    except Exception as e:
                        return {
                            "success": False,
                            "message": f"❌ Failed to open {app_name}: {str(e)}",
                        }

            # If path not found, try to launch by name
            try:
                subprocess.Popen([app_config["exe"]], shell=True)
                return {
                    "success": True,
                    "message": f"✅ Attempted to launch {app_name}",
                    "note": "Launched without full path",
                }
            except Exception as e:
                return {
                    "success": False,
                    "message": f"❌ Could not find {app_name}. Install path unknown.",
                }

        # Try to open as custom command/path
        try:
            subprocess.Popen([app_name], shell=True)
            return {"success": True, "message": f"✅ Executed: {app_name}"}
        except Exception as e:
            return {
                "success": False,
                "message": f"❌ Failed to execute {app_name}: {str(e)}",
            }

    def close_app(self, app_name: str, force: bool = False) -> Dict:
        """
        Close an application

        Args:
            app_name: Name of app to close
            force: If True, force kill the process

        Returns:
            Dict with success status
        """
        self._update_running_apps()
        app_name_lower = app_name.lower()

        # Find the process
        pid = self.running_apps.get(app_name_lower)

        if not pid:
            # Try to find by partial name match
            for proc in psutil.process_iter(["pid", "name"]):
                try:
                    if app_name_lower in proc.info["name"].lower():
                        pid = proc.info["pid"]
                        break
                except:
                    pass

        if not pid:
            return {"success": False, "message": f"❌ {app_name} is not running"}

        try:
            process = psutil.Process(pid)

            if force:
                process.kill()
            else:
                process.terminate()

            time.sleep(1)
            self._update_running_apps()

            return {"success": True, "message": f"✅ Closed {app_name}"}

        except psutil.NoSuchProcess:
            return {"success": True, "message": f"ℹ️ {app_name} was already closed"}
        except Exception as e:
            return {
                "success": False,
                "message": f"❌ Failed to close {app_name}: {str(e)}",
            }

    def focus_app(self, app_name: str) -> Dict:
        """
        Bring application window to foreground

        Args:
            app_name: Name of app to focus

        Returns:
            Dict with success status
        """
        self._update_running_apps()
        app_name_lower = app_name.lower()

        # Find PID
        pid = self.running_apps.get(app_name_lower)

        if not pid:
            # Try to find by name
            for proc in psutil.process_iter(["pid", "name"]):
                try:
                    if app_name_lower in proc.info["name"].lower():
                        pid = proc.info["pid"]
                        break
                except:
                    pass

        if not pid:
            return {"success": False, "message": f"❌ {app_name} is not running"}

        # Find window handle for this process
        def callback(hwnd, extra):
            if win32gui.IsWindowVisible(hwnd):
                try:
                    _, window_pid = win32process.GetWindowThreadProcessId(hwnd)
                    if window_pid == pid:
                        extra.append(hwnd)
                except:
                    pass
            return True

        windows = []
        win32gui.EnumWindows(callback, windows)

        if not windows:
            return {
                "success": False,
                "message": f"❌ Could not find window for {app_name}",
            }

        # Focus the first found window
        hwnd = windows[0]

        try:
            # Show window if minimized
            if win32gui.IsIconic(hwnd):
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)

            # Bring to front
            win32gui.SetForegroundWindow(hwnd)

            return {"success": True, "message": f"✅ Focused {app_name}"}

        except Exception as e:
            return {
                "success": False,
                "message": f"❌ Failed to focus {app_name}: {str(e)}",
            }

    def list_running_apps(self) -> Dict:
        """
        List all running applications

        Returns:
            Dict with list of running apps
        """
        self._update_running_apps()

        apps = []
        for proc in psutil.process_iter(["pid", "name", "memory_info"]):
            try:
                pinfo = proc.info
                if pinfo["name"].endswith(".exe"):
                    apps.append(
                        {
                            "name": pinfo["name"],
                            "pid": pinfo["pid"],
                            "memory_mb": round(
                                pinfo["memory_info"].rss / 1024 / 1024, 2
                            ),
                        }
                    )
            except:
                pass

        # Sort by memory usage
        apps.sort(key=lambda x: x["memory_mb"], reverse=True)

        return {
            "success": True,
            "apps": apps[:20],  # Top 20 by memory
            "count": len(apps),
        }

    def is_app_running(self, app_name: str) -> bool:
        """Check if an app is currently running"""
        self._update_running_apps()
        return app_name.lower() in self.running_apps

    def get_app_info(self, app_name: str) -> Dict:
        """Get information about a specific app"""
        self._update_running_apps()
        app_name_lower = app_name.lower()

        pid = self.running_apps.get(app_name_lower)

        if not pid:
            return {"running": False, "message": f"{app_name} is not running"}

        try:
            process = psutil.Process(pid)
            info = {
                "running": True,
                "name": app_name,
                "pid": pid,
                "memory_mb": round(process.memory_info().rss / 1024 / 1024, 2),
                "cpu_percent": process.cpu_percent(),
                "create_time": process.create_time(),
                "exe": process.exe(),
            }
            return info

        except psutil.NoSuchProcess:
            return {"running": False, "message": f"{app_name} process not found"}
