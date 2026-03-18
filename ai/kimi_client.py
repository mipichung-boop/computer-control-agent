"""
Kimi Client (NVIDIA API)
Handles communication with Kimi K2.5 and other NVIDIA-hosted models
"""

import requests
import json
import base64
from typing import Dict, List, Optional, Any
from pathlib import Path

from config import NVIDIA_API_KEY, MODELS


class KimiClient:
    """Client for Kimi K2.5 via NVIDIA API"""

    def __init__(self, model_key: str = "kimi"):
        self.model_key = model_key
        self.config = MODELS.get(model_key, MODELS["kimi"])
        self.api_key = NVIDIA_API_KEY
        self.endpoint = self.config.get(
            "endpoint", "https://integrate.api.nvidia.com/v1/chat/completions"
        )

    def is_available(self) -> bool:
        """Check if API key is configured"""
        return self.api_key and self.api_key != "YOUR_NVIDIA_API_KEY_HERE"

    def _get_headers(self) -> Dict[str, str]:
        """Get request headers"""
        return {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }

    def chat(
        self,
        prompt: str,
        system_prompt: str = None,
        temperature: float = None,
        max_tokens: int = None,
    ) -> Dict[str, Any]:
        """
        Send chat request to NVIDIA API

        Returns:
            Dict with 'success', 'response', 'tokens_input', 'tokens_output', 'error'
        """
        if not self.is_available():
            return {
                "success": False,
                "response": None,
                "tokens_input": 0,
                "tokens_output": 0,
                "error": "NVIDIA API key not configured",
            }

        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})

            payload = {
                "model": self.config.get("model_id"),
                "messages": messages,
                "temperature": temperature or self.config.get("temperature", 0.7),
                "max_tokens": max_tokens or self.config.get("max_tokens", 4096),
            }

            response = requests.post(
                self.endpoint, headers=self._get_headers(), json=payload, timeout=60
            )

            if response.status_code == 200:
                data = response.json()
                content = data["choices"][0]["message"]["content"]
                usage = data.get("usage", {})

                return {
                    "success": True,
                    "response": content,
                    "tokens_input": usage.get("prompt_tokens", 0),
                    "tokens_output": usage.get("completion_tokens", 0),
                    "error": None,
                }
            else:
                error_msg = f"HTTP {response.status_code}"
                try:
                    error_data = response.json()
                    error_msg += (
                        f": {error_data.get('error', {}).get('message', response.text)}"
                    )
                except:
                    error_msg += f": {response.text}"

                return {
                    "success": False,
                    "response": None,
                    "tokens_input": 0,
                    "tokens_output": 0,
                    "error": error_msg,
                }

        except requests.exceptions.Timeout:
            return {
                "success": False,
                "response": None,
                "tokens_input": 0,
                "tokens_output": 0,
                "error": "NVIDIA API request timed out",
            }
        except Exception as e:
            return {
                "success": False,
                "response": None,
                "tokens_input": 0,
                "tokens_output": 0,
                "error": str(e),
            }

    def chat_with_image(
        self,
        prompt: str,
        image_path: str,
        system_prompt: str = None,
        temperature: float = None,
        max_tokens: int = None,
    ) -> Dict[str, Any]:
        """
        Send chat request with image to NVIDIA API

        Args:
            prompt: Text prompt
            image_path: Path to image file
            system_prompt: Optional system instructions
            temperature: Creativity parameter
            max_tokens: Maximum response tokens

        Returns:
            Dict with 'success', 'response', 'tokens_input', 'tokens_output', 'error'
        """
        if not self.is_available():
            return {
                "success": False,
                "response": None,
                "tokens_input": 0,
                "tokens_output": 0,
                "error": "NVIDIA API key not configured",
            }

        if not self.config.get("vision_capable", False):
            return {
                "success": False,
                "response": None,
                "tokens_input": 0,
                "tokens_output": 0,
                "error": f"Model {self.model_key} does not support vision",
            }

        try:
            # Read and encode image
            with open(image_path, "rb") as f:
                image_data = base64.b64encode(f.read()).decode("utf-8")

            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})

            messages.append(
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/png;base64,{image_data}"},
                        },
                    ],
                }
            )

            payload = {
                "model": self.config.get("model_id"),
                "messages": messages,
                "temperature": temperature or self.config.get("temperature", 0.7),
                "max_tokens": max_tokens or self.config.get("max_tokens", 4096),
            }

            response = requests.post(
                self.endpoint, headers=self._get_headers(), json=payload, timeout=120
            )

            if response.status_code == 200:
                data = response.json()
                content = data["choices"][0]["message"]["content"]
                usage = data.get("usage", {})

                return {
                    "success": True,
                    "response": content,
                    "tokens_input": usage.get("prompt_tokens", 0),
                    "tokens_output": usage.get("completion_tokens", 0),
                    "error": None,
                }
            else:
                error_msg = f"HTTP {response.status_code}"
                try:
                    error_data = response.json()
                    error_msg += (
                        f": {error_data.get('error', {}).get('message', response.text)}"
                    )
                except:
                    error_msg += f": {response.text}"

                return {
                    "success": False,
                    "response": None,
                    "tokens_input": 0,
                    "tokens_output": 0,
                    "error": error_msg,
                }

        except FileNotFoundError:
            return {
                "success": False,
                "response": None,
                "tokens_input": 0,
                "tokens_output": 0,
                "error": f"Image file not found: {image_path}",
            }
        except Exception as e:
            return {
                "success": False,
                "response": None,
                "tokens_input": 0,
                "tokens_output": 0,
                "error": str(e),
            }

    def generate_action_plan(
        self, screenshot_analysis: str, task: str
    ) -> Dict[str, Any]:
        """Generate action plan based on screenshot analysis"""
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
}"""

        prompt = f"Task: {task}\n\nCurrent screen: {screenshot_analysis}\n\nCreate an action plan."

        return self.chat(prompt, system_prompt, temperature=0.3)
