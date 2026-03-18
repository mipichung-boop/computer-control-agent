"""
Screenshot Manager
Handles screenshot capture for AI vision analysis
"""

import pyautogui
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional
from PIL import Image

from config import LOGS_DIR


class ScreenshotManager:
    """Manager for taking and handling screenshots"""

    def __init__(self):
        self.screenshot_dir = LOGS_DIR / "screenshots"
        self.screenshot_dir.mkdir(parents=True, exist_ok=True)
        self.last_screenshot_path: Optional[Path] = None

    def take_screenshot(self, filename: str = None) -> Dict:
        """
        Take a screenshot of the entire screen

        Args:
            filename: Optional custom filename

        Returns:
            Dict with path and success status
        """
        try:
            # Generate filename if not provided
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"screenshot_{timestamp}.png"

            filepath = self.screenshot_dir / filename

            # Take screenshot
            screenshot = pyautogui.screenshot()
            screenshot.save(str(filepath))

            self.last_screenshot_path = filepath

            return {
                "success": True,
                "path": str(filepath),
                "filename": filename,
                "message": f"✅ Screenshot saved: {filename}",
            }

        except Exception as e:
            return {
                "success": False,
                "path": None,
                "message": f"❌ Screenshot failed: {str(e)}",
            }

    def get_last_screenshot(self) -> Optional[str]:
        """Get path to last screenshot taken"""
        if self.last_screenshot_path and self.last_screenshot_path.exists():
            return str(self.last_screenshot_path)
        return None

    def take_screenshot_of_region(
        self, x: int, y: int, width: int, height: int, filename: str = None
    ) -> Dict:
        """
        Take screenshot of specific screen region

        Args:
            x: X coordinate
            y: Y coordinate
            width: Region width
            height: Region height
            filename: Optional custom filename

        Returns:
            Dict with path and success status
        """
        try:
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"region_{x}_{y}_{timestamp}.png"

            filepath = self.screenshot_dir / filename

            # Take screenshot of region
            screenshot = pyautogui.screenshot(region=(x, y, width, height))
            screenshot.save(str(filepath))

            return {
                "success": True,
                "path": str(filepath),
                "filename": filename,
                "message": f"✅ Region screenshot saved: {filename}",
            }

        except Exception as e:
            return {
                "success": False,
                "path": None,
                "message": f"❌ Region screenshot failed: {str(e)}",
            }

    def list_screenshots(self, limit: int = 10) -> Dict:
        """
        List recent screenshots

        Args:
            limit: Maximum number to return

        Returns:
            Dict with list of screenshots
        """
        try:
            screenshots = []
            for file in sorted(
                self.screenshot_dir.glob("*.png"),
                key=lambda x: x.stat().st_mtime,
                reverse=True,
            ):
                if len(screenshots) >= limit:
                    break

                stat = file.stat()
                screenshots.append(
                    {
                        "filename": file.name,
                        "path": str(file),
                        "size": stat.st_size,
                        "created": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    }
                )

            return {
                "success": True,
                "screenshots": screenshots,
                "count": len(screenshots),
            }

        except Exception as e:
            return {
                "success": False,
                "screenshots": [],
                "message": f"❌ Failed to list screenshots: {str(e)}",
            }

    def cleanup_old_screenshots(self, days: int = 7) -> Dict:
        """
        Delete screenshots older than specified days

        Args:
            days: Delete screenshots older than this many days

        Returns:
            Dict with deletion count
        """
        try:
            from datetime import timedelta

            deleted_count = 0
            cutoff_time = datetime.now() - timedelta(days=days)

            for file in self.screenshot_dir.glob("*.png"):
                file_time = datetime.fromtimestamp(file.stat().st_mtime)
                if file_time < cutoff_time:
                    file.unlink()
                    deleted_count += 1

            return {
                "success": True,
                "deleted": deleted_count,
                "message": f"✅ Deleted {deleted_count} old screenshots",
            }

        except Exception as e:
            return {
                "success": False,
                "deleted": 0,
                "message": f"❌ Cleanup failed: {str(e)}",
            }
