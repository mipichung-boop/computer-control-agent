"""
UI Controller
Handles mouse and keyboard automation
"""

import pyautogui
import time
from typing import Dict, List, Tuple, Optional
import json

# Configure pyautogui for safety
pyautogui.FAILSAFE = True  # Move mouse to corner to abort
pyautogui.PAUSE = 0.1


class UIController:
    """Controller for UI automation"""

    def __init__(self):
        self.screen_width, self.screen_height = pyautogui.size()

    def click(self, x: int, y: int, button: str = "left", clicks: int = 1) -> Dict:
        """
        Click at screen coordinates

        Args:
            x: X coordinate
            y: Y coordinate
            button: "left", "right", or "middle"
            clicks: Number of clicks

        Returns:
            Dict with success status
        """
        try:
            # Validate coordinates
            if not (0 <= x <= self.screen_width and 0 <= y <= self.screen_height):
                return {
                    "success": False,
                    "message": f"❌ Coordinates ({x}, {y}) out of screen bounds ({self.screen_width}x{self.screen_height})",
                }

            pyautogui.click(x, y, button=button, clicks=clicks)

            return {
                "success": True,
                "message": f"✅ Clicked at ({x}, {y}) with {button} button",
            }

        except Exception as e:
            return {"success": False, "message": f"❌ Click failed: {str(e)}"}

    def double_click(self, x: int, y: int) -> Dict:
        """Double click at coordinates"""
        return self.click(x, y, clicks=2)

    def right_click(self, x: int, y: int) -> Dict:
        """Right click at coordinates"""
        return self.click(x, y, button="right")

    def move_to(self, x: int, y: int, duration: float = 0.5) -> Dict:
        """
        Move mouse to coordinates

        Args:
            x: X coordinate
            y: Y coordinate
            duration: Time to take for movement

        Returns:
            Dict with success status
        """
        try:
            pyautogui.moveTo(x, y, duration=duration)

            return {"success": True, "message": f"✅ Moved mouse to ({x}, {y})"}

        except Exception as e:
            return {"success": False, "message": f"❌ Move failed: {str(e)}"}

    def get_mouse_position(self) -> Dict:
        """Get current mouse position"""
        x, y = pyautogui.position()
        return {"success": True, "x": x, "y": y, "message": f"Mouse at ({x}, {y})"}

    def type_text(self, text: str, interval: float = 0.01) -> Dict:
        """
        Type text

        Args:
            text: Text to type
            interval: Seconds between keystrokes

        Returns:
            Dict with success status
        """
        try:
            pyautogui.typewrite(text, interval=interval)

            return {
                "success": True,
                "message": f"✅ Typed: {text[:50]}{'...' if len(text) > 50 else ''}",
            }

        except Exception as e:
            return {"success": False, "message": f"❌ Type failed: {str(e)}"}

    def press_key(self, key: str) -> Dict:
        """
        Press a key

        Args:
            key: Key name (enter, tab, escape, space, etc.)

        Returns:
            Dict with success status
        """
        try:
            pyautogui.press(key)

            return {"success": True, "message": f"✅ Pressed key: {key}"}

        except Exception as e:
            return {"success": False, "message": f"❌ Key press failed: {str(e)}"}

    def hotkey(self, *keys: str) -> Dict:
        """
        Press key combination

        Args:
            *keys: Keys to press together (e.g., "ctrl", "c")

        Returns:
            Dict with success status
        """
        try:
            pyautogui.hotkey(*keys)

            return {
                "success": True,
                "message": f"✅ Hotkey pressed: {' + '.join(keys)}",
            }

        except Exception as e:
            return {"success": False, "message": f"❌ Hotkey failed: {str(e)}"}

    def scroll(self, amount: int, x: int = None, y: int = None) -> Dict:
        """
        Scroll mouse wheel

        Args:
            amount: Positive for up, negative for down
            x: Optional X position to scroll at
            y: Optional Y position to scroll at

        Returns:
            Dict with success status
        """
        try:
            if x is not None and y is not None:
                pyautogui.scroll(amount, x, y)
            else:
                pyautogui.scroll(amount)

            direction = "up" if amount > 0 else "down"
            return {
                "success": True,
                "message": f"✅ Scrolled {direction} {abs(amount)} units",
            }

        except Exception as e:
            return {"success": False, "message": f"❌ Scroll failed: {str(e)}"}

    def drag_to(
        self, x: int, y: int, duration: float = 0.5, button: str = "left"
    ) -> Dict:
        """
        Drag mouse to coordinates

        Args:
            x: Target X coordinate
            y: Target Y coordinate
            duration: Time for drag
            button: Mouse button to hold

        Returns:
            Dict with success status
        """
        try:
            pyautogui.dragTo(x, y, duration=duration, button=button)

            return {"success": True, "message": f"✅ Dragged to ({x}, {y})"}

        except Exception as e:
            return {"success": False, "message": f"❌ Drag failed: {str(e)}"}

    def wait(self, seconds: float) -> Dict:
        """
        Wait for specified seconds

        Args:
            seconds: Time to wait

        Returns:
            Dict with success status
        """
        time.sleep(seconds)
        return {"success": True, "message": f"✅ Waited {seconds} seconds"}

    def execute_action_plan(self, actions: List[Dict]) -> Dict:
        """
        Execute a list of actions from an action plan

        Args:
            actions: List of action dicts from AI

        Returns:
            Dict with results of all actions
        """
        results = []
        all_success = True

        for i, action in enumerate(actions):
            action_type = action.get("type")
            description = action.get("description", f"Action {i + 1}")

            result = {"action": description, "success": False}

            try:
                if action_type == "click":
                    x = action["x"]
                    y = action["y"]
                    res = self.click(x, y)
                    result.update(res)

                elif action_type == "type":
                    text = action["text"]
                    res = self.type_text(text)
                    result.update(res)

                elif action_type == "wait":
                    seconds = action["seconds"]
                    res = self.wait(seconds)
                    result.update(res)

                elif action_type == "press":
                    key = action["key"]
                    res = self.press_key(key)
                    result.update(res)

                elif action_type == "hotkey":
                    keys = action.get("keys", [])
                    res = self.hotkey(*keys)
                    result.update(res)

                elif action_type == "screenshot":
                    # This is handled by the screenshot module
                    result["success"] = True
                    result["message"] = "Screenshot requested"

                else:
                    result["message"] = f"❌ Unknown action type: {action_type}"

                if not result["success"]:
                    all_success = False

            except Exception as e:
                result["success"] = False
                result["message"] = f"❌ Error: {str(e)}"
                all_success = False

            results.append(result)

        return {
            "success": all_success,
            "results": results,
            "message": f"✅ Executed {len(results)} actions"
            if all_success
            else f"⚠️ Completed with {len([r for r in results if not r['success']])} errors",
        }

    def get_screen_info(self) -> Dict:
        """Get screen information"""
        return {
            "success": True,
            "width": self.screen_width,
            "height": self.screen_height,
            "message": f"Screen size: {self.screen_width}x{self.screen_height}",
        }
