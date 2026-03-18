"""
AI Router
Manages model switching and intelligent routing between primary and fallback models
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
import time
import threading

from config import PRIMARY_MODEL, FALLBACK_MODEL, SCREENSHOT_MODEL, MODELS, RATE_LIMITS
from .ollama_client import OllamaClient
from .kimi_client import KimiClient
from .usage_monitor import usage_monitor


@dataclass
class ModelStatus:
    """Status of a model"""

    key: str
    name: str
    type: str
    available: bool
    last_used: float
    error_count: int


class AIRouter:
    """
    Intelligent AI Router with model switching and fallback handling

    Flow:
    1. Try Primary Model (Kimi K2.5) first
    2. If fails → Fallback to Qwen 3.5
    3. Track usage and costs
    4. Allow manual model switching
    """

    def __init__(self, primary_model: str = None, fallback_model: str = None):
        self.primary_model = primary_model or PRIMARY_MODEL
        self.fallback_model = fallback_model or FALLBACK_MODEL
        self.screenshot_model = SCREENSHOT_MODEL

        # Initialize clients
        self.clients: Dict[str, Any] = {}
        self._init_clients()

        # Rate limiting
        self.last_request_time: Dict[str, float] = {}
        self.rate_limit_lock = threading.Lock()

        # Status tracking
        self.model_status: Dict[str, ModelStatus] = {}
        self._update_status()

    def _init_clients(self):
        """Initialize model clients"""
        for model_key, config in MODELS.items():
            if config["type"] == "local":
                self.clients[model_key] = OllamaClient(config["model_id"])
            elif config["provider"] == "nvidia":
                self.clients[model_key] = KimiClient(model_key)

    def _update_status(self):
        """Update availability status of all models"""
        for model_key, config in MODELS.items():
            client = self.clients.get(model_key)
            is_available = client.is_available() if client else False

            self.model_status[model_key] = ModelStatus(
                key=model_key,
                name=config["name"],
                type=config["type"],
                available=is_available,
                last_used=self.last_request_time.get(model_key, 0),
                error_count=0,
            )

    def _check_rate_limit(self, model: str) -> bool:
        """Check if request is within rate limit"""
        with self.rate_limit_lock:
            now = time.time()
            limit = RATE_LIMITS.get(model, 10)  # Default 10 req/min
            min_interval = 60.0 / limit

            last_time = self.last_request_time.get(model, 0)
            if now - last_time < min_interval:
                return False

            self.last_request_time[model] = now
            return True

    def switch_primary_model(self, model_key: str) -> Dict[str, Any]:
        """
        Switch primary model

        Args:
            model_key: Key of model to set as primary

        Returns:
            Result dict with success status
        """
        if model_key not in MODELS:
            available = ", ".join(MODELS.keys())
            return {
                "success": False,
                "message": f"Unknown model: {model_key}. Available: {available}",
            }

        model_config = MODELS[model_key]
        client = self.clients.get(model_key)

        if not client or not client.is_available():
            return {
                "success": False,
                "message": f"Model {model_key} ({model_config['name']}) is not available",
            }

        self.primary_model = model_key
        self._update_status()

        return {
            "success": True,
            "message": f"✅ Primary model switched to {model_config['name']} ({model_key})",
        }

    def get_available_models(self) -> List[Dict[str, Any]]:
        """Get list of available models with their status"""
        self._update_status()
        models = []

        for key, status in self.model_status.items():
            config = MODELS[key]
            models.append(
                {
                    "key": key,
                    "name": config["name"],
                    "type": config["type"],
                    "available": status.available,
                    "vision": config.get("vision_capable", False),
                    "is_primary": key == self.primary_model,
                    "is_fallback": key == self.fallback_model,
                    "is_screenshot": key == self.screenshot_model,
                }
            )

        return models

    def chat(
        self,
        prompt: str,
        use_vision: bool = False,
        system_prompt: str = None,
        image_path: str = None,
        force_model: str = None,
    ) -> Dict[str, Any]:
        """
        Chat with automatic model routing and fallback

        Args:
            prompt: User prompt
            use_vision: Whether this requires vision capabilities
            system_prompt: Optional system instructions
            image_path: Path to image for vision tasks
            force_model: Force specific model (overrides routing)

        Returns:
            Response dict with model used and result
        """
        # Determine which model to use
        if force_model:
            model_key = force_model
        elif image_path or use_vision:
            # Screenshot analysis always uses local model
            model_key = self.screenshot_model
        else:
            model_key = self.primary_model

        # Try primary model
        result = self._try_model(model_key, prompt, system_prompt, image_path)

        if result["success"]:
            return {
                "success": True,
                "model_used": model_key,
                "response": result["response"],
                "tokens_input": result.get("tokens_input", 0),
                "tokens_output": result.get("tokens_output", result.get("tokens", 0)),
                "fallback_used": False,
            }

        # If primary failed and it's not already the fallback, try fallback
        if model_key != self.fallback_model:
            print(f"Primary model {model_key} failed: {result.get('error')}")
            print(f"Trying fallback model: {self.fallback_model}")

            fallback_result = self._try_model(
                self.fallback_model, prompt, system_prompt, image_path
            )

            if fallback_result["success"]:
                return {
                    "success": True,
                    "model_used": self.fallback_model,
                    "response": fallback_result["response"],
                    "tokens_input": fallback_result.get("tokens_input", 0),
                    "tokens_output": fallback_result.get(
                        "tokens_output", fallback_result.get("tokens", 0)
                    ),
                    "fallback_used": True,
                    "primary_error": result.get("error"),
                }
            else:
                return {
                    "success": False,
                    "model_used": None,
                    "response": None,
                    "error": f"Primary ({model_key}): {result.get('error')}\n"
                    f"Fallback ({self.fallback_model}): {fallback_result.get('error')}",
                }

        return {
            "success": False,
            "model_used": None,
            "response": None,
            "error": result.get("error"),
        }

    def _try_model(
        self,
        model_key: str,
        prompt: str,
        system_prompt: str = None,
        image_path: str = None,
    ) -> Dict[str, Any]:
        """Try to get response from a specific model"""
        client = self.clients.get(model_key)

        if not client:
            return {"success": False, "error": f"Client for {model_key} not found"}

        if not client.is_available():
            return {"success": False, "error": f"Model {model_key} not available"}

        # Check rate limit
        model_config = MODELS.get(model_key, {})
        if model_config.get("type") == "cloud":
            if not self._check_rate_limit(model_key):
                return {
                    "success": False,
                    "error": f"Rate limit exceeded for {model_key}",
                }

        # Make request
        if image_path:
            result = client.chat_with_image(prompt, image_path, system_prompt)
        else:
            result = client.chat(prompt, system_prompt)

        # Log usage if successful and it's a cloud model
        if result["success"] and model_config.get("type") == "cloud":
            alert = usage_monitor.log_usage(
                model=model_key,
                provider=model_config.get("provider", "unknown"),
                tokens_input=result.get("tokens_input", 0),
                tokens_output=result.get("tokens_output", result.get("tokens", 0)),
                success=True,
            )
            if alert:
                result["usage_alert"] = alert

        return result

    def generate_action_plan(
        self, task: str, screenshot_path: str = None
    ) -> Dict[str, Any]:
        """
        Generate action plan for a task

        Flow:
        1. Analyze screenshot (always use local model)
        2. Generate action plan (use primary model)
        3. Return structured plan
        """
        # Step 1: Analyze screenshot with local model
        if screenshot_path:
            vision_prompt = "Describe this screenshot in detail. What applications are open? What UI elements do you see (buttons, menus, text fields)? Where are they located on screen?"

            vision_result = self.chat(
                prompt=vision_prompt,
                image_path=screenshot_path,
                force_model=self.screenshot_model,
            )

            if not vision_result["success"]:
                return {
                    "success": False,
                    "error": f"Screenshot analysis failed: {vision_result.get('error')}",
                }

            screenshot_description = vision_result["response"]
        else:
            screenshot_description = "No screenshot provided"

        # Step 2: Generate action plan with primary model
        system_prompt = """You are a computer automation assistant.
Based on the screenshot description and task, create a step-by-step action plan.

Available actions:
- click(x, y): Click at coordinates
- type(text): Type text
- wait(seconds): Wait for UI to update
- press(key): Press a key (enter, tab, escape, etc.)
- screenshot: Take new screenshot
- hotkey(key1, key2): Press key combination

Respond ONLY in this JSON format:
{
  "understanding": "Brief description of current screen state",
  "plan": ["Step 1 description", "Step 2 description", ...],
  "actions": [
    {"type": "click", "x": 100, "y": 200, "description": "Click on element"},
    {"type": "type", "text": "Hello", "description": "Type text"},
    {"type": "wait", "seconds": 2, "description": "Wait for UI"},
    {"type": "press", "key": "enter", "description": "Press key"},
    {"type": "hotkey", "keys": ["ctrl", "c"], "description": "Copy"},
    {"type": "screenshot", "description": "Take screenshot"}
  ],
  "success_criteria": "How to verify the task is complete"
}"""

        prompt = f"""Task: {task}

Screenshot Analysis: {screenshot_description}

Generate an action plan to complete this task."""

        plan_result = self.chat(
            prompt, system_prompt=system_prompt, force_model=self.primary_model
        )

        if not plan_result["success"]:
            return {
                "success": False,
                "error": f"Action plan generation failed: {plan_result.get('error')}",
            }

        # Try to parse JSON response
        import json

        try:
            plan_data = json.loads(plan_result["response"])
            return {
                "success": True,
                "model_used": plan_result["model_used"],
                "screenshot_analysis": screenshot_description,
                "plan": plan_data,
                "fallback_used": plan_result.get("fallback_used", False),
            }
        except json.JSONDecodeError:
            # Return raw response if JSON parsing fails
            return {
                "success": True,
                "model_used": plan_result["model_used"],
                "screenshot_analysis": screenshot_description,
                "raw_response": plan_result["response"],
                "fallback_used": plan_result.get("fallback_used", False),
            }

    def get_current_config(self) -> Dict[str, Any]:
        """Get current configuration"""
        return {
            "primary_model": self.primary_model,
            "fallback_model": self.fallback_model,
            "screenshot_model": self.screenshot_model,
            "models": self.get_available_models(),
        }


# Global router instance
ai_router = AIRouter()
