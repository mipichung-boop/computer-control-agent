"""
Ollama Client for Local AI Models
Handles communication with local Qwen and other Ollama models
"""

import requests
import json
import base64
from typing import Dict, List, Optional, Any
from pathlib import Path

from config import OLLAMA_HOST, OLLAMA_TIMEOUT


class OllamaClient:
    """Client for Ollama API (local models)"""

    def __init__(self, model: str = "qwen3.5"):
        self.model = model
        self.base_url = OLLAMA_HOST
        self.timeout = OLLAMA_TIMEOUT

    def is_available(self) -> bool:
        """Check if Ollama server is running"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False

    def list_models(self) -> List[str]:
        """List available local models"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=self.timeout)
            if response.status_code == 200:
                data = response.json()
                return [model["name"] for model in data.get("models", [])]
            return []
        except Exception as e:
            print(f"Error listing models: {e}")
            return []

    def chat(
        self,
        prompt: str,
        system_prompt: str = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> Dict[str, Any]:
        """
        Send chat request to Ollama

        Returns:
            Dict with 'success', 'response', 'tokens', 'error'
        """
        try:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens,
                },
            }

            if system_prompt:
                payload["system"] = system_prompt

            response = requests.post(
                f"{self.base_url}/api/generate", json=payload, timeout=self.timeout
            )

            if response.status_code == 200:
                data = response.json()
                return {
                    "success": True,
                    "response": data.get("response", ""),
                    "tokens": data.get("eval_count", 0),
                    "error": None,
                }
            else:
                return {
                    "success": False,
                    "response": None,
                    "tokens": 0,
                    "error": f"HTTP {response.status_code}: {response.text}",
                }

        except requests.exceptions.Timeout:
            return {
                "success": False,
                "response": None,
                "tokens": 0,
                "error": "Ollama request timed out. Is the server running?",
            }
        except Exception as e:
            return {"success": False, "response": None, "tokens": 0, "error": str(e)}

    def chat_with_image(
        self,
        prompt: str,
        image_path: str,
        system_prompt: str = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> Dict[str, Any]:
        """
        Send chat request with image to Ollama (vision capability)

        Args:
            prompt: Text prompt
            image_path: Path to image file
            system_prompt: Optional system instructions
            temperature: Creativity parameter
            max_tokens: Maximum response tokens

        Returns:
            Dict with 'success', 'response', 'tokens', 'error'
        """
        try:
            # Read and encode image
            with open(image_path, "rb") as f:
                image_data = base64.b64encode(f.read()).decode("utf-8")

            payload = {
                "model": self.model,
                "prompt": prompt,
                "images": [image_data],
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens,
                },
            }

            if system_prompt:
                payload["system"] = system_prompt

            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=120,  # Longer timeout for vision
            )

            if response.status_code == 200:
                data = response.json()
                return {
                    "success": True,
                    "response": data.get("response", ""),
                    "tokens": data.get("eval_count", 0),
                    "error": None,
                }
            else:
                return {
                    "success": False,
                    "response": None,
                    "tokens": 0,
                    "error": f"HTTP {response.status_code}: {response.text}",
                }

        except FileNotFoundError:
            return {
                "success": False,
                "response": None,
                "tokens": 0,
                "error": f"Image file not found: {image_path}",
            }
        except Exception as e:
            return {"success": False, "response": None, "tokens": 0, "error": str(e)}

    def generate_action_plan(
        self, screenshot_analysis: str, task: str
    ) -> Dict[str, Any]:
        """
        Generate action plan based on screenshot analysis

        Args:
            screenshot_analysis: Description of what's on screen
            task: What the user wants to do

        Returns:
            Action plan with steps
        """
        system_prompt = """You are a computer automation assistant. 
Based on the screenshot description and task, create a step-by-step action plan.

Available actions:
- click(x, y): Click at coordinates
- type(text): Type text
- wait(seconds): Wait for UI to update
- press(key): Press a key (enter, tab, escape, etc.)
- screenshot: Take new screenshot
- hotkey(key1, key2): Press key combination

Respond in JSON format:
{
  "understanding": "What you see on screen",
  "plan": ["step 1", "step 2", ...],
  "actions": [
    {"type": "click", "x": 100, "y": 200, "description": "Click Zoom icon"},
    {"type": "wait", "seconds": 2},
    ...
  ],
  "success_criteria": "How to verify task is complete"
}
"""

        prompt = f"""Task: {task}

Current screen: {screenshot_analysis}

Create an action plan."""

        return self.chat(prompt, system_prompt, temperature=0.3)
