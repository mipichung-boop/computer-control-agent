"""
Model Usage Monitor
Tracks API usage for cloud models with alerts and statistics
"""

import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
import threading

from config import (
    USAGE_LOG_FILE,
    ENABLE_USAGE_MONITORING,
    USAGE_ALERT_THRESHOLD,
    USAGE_RESET_INTERVAL,
)


@dataclass
class UsageEntry:
    """Single API usage entry"""

    timestamp: str
    model: str
    provider: str
    tokens_input: int
    tokens_output: int
    cost: float  # Estimated cost in USD
    success: bool
    error_message: Optional[str] = None


class UsageMonitor:
    """Monitor and track model API usage"""

    def __init__(self):
        self.usage_data: Dict = {}
        self.lock = threading.Lock()
        self._load_usage()

    def _load_usage(self):
        """Load existing usage data"""
        if not ENABLE_USAGE_MONITORING:
            return

        try:
            if Path(USAGE_LOG_FILE).exists():
                with open(USAGE_LOG_FILE, "r", encoding="utf-8") as f:
                    self.usage_data = json.load(f)
            else:
                self._init_usage_data()
        except Exception as e:
            print(f"Error loading usage data: {e}")
            self._init_usage_data()

    def _init_usage_data(self):
        """Initialize empty usage data structure"""
        self.usage_data = {
            "created_at": datetime.now().isoformat(),
            "last_reset": datetime.now().isoformat(),
            "total_calls": 0,
            "models": {},
            "daily_stats": {},
        }

    def _save_usage(self):
        """Save usage data to file"""
        if not ENABLE_USAGE_MONITORING:
            return

        try:
            Path(USAGE_LOG_FILE).parent.mkdir(parents=True, exist_ok=True)
            with open(USAGE_LOG_FILE, "w", encoding="utf-8") as f:
                json.dump(self.usage_data, f, indent=2)
        except Exception as e:
            print(f"Error saving usage data: {e}")

    def _check_reset(self):
        """Check if usage should be reset based on interval"""
        if USAGE_RESET_INTERVAL == "never":
            return

        last_reset = datetime.fromisoformat(
            self.usage_data.get("last_reset", datetime.now().isoformat())
        )
        now = datetime.now()

        should_reset = False
        if USAGE_RESET_INTERVAL == "daily":
            should_reset = (now - last_reset) >= timedelta(days=1)
        elif USAGE_RESET_INTERVAL == "weekly":
            should_reset = (now - last_reset) >= timedelta(weeks=1)
        elif USAGE_RESET_INTERVAL == "monthly":
            should_reset = (now - last_reset) >= timedelta(days=30)

        if should_reset:
            self._reset_usage()

    def _reset_usage(self):
        """Reset usage statistics"""
        with self.lock:
            self._init_usage_data()
            self._save_usage()

    def _calculate_cost(
        self, model: str, tokens_input: int, tokens_output: int
    ) -> float:
        """Calculate estimated cost for API call"""
        # NVIDIA API pricing (adjust based on actual pricing)
        pricing = {
            "kimi": {
                "input": 0.000002,
                "output": 0.000006,
            },  # $0.002/1M input, $0.006/1M output
            "nemotron": {"input": 0.000002, "output": 0.000004},
            "llama3": {"input": 0.000001, "output": 0.000002},
        }

        if model in pricing:
            cost = (
                tokens_input * pricing[model]["input"]
                + tokens_output * pricing[model]["output"]
            )
            return round(cost, 6)
        return 0.0

    def log_usage(
        self,
        model: str,
        provider: str,
        tokens_input: int = 0,
        tokens_output: int = 0,
        success: bool = True,
        error_message: Optional[str] = None,
    ) -> Optional[str]:
        """
        Log a model API usage

        Returns:
            Alert message if threshold reached, None otherwise
        """
        if not ENABLE_USAGE_MONITORING:
            return None

        with self.lock:
            self._check_reset()

            cost = self._calculate_cost(model, tokens_input, tokens_output)

            entry = UsageEntry(
                timestamp=datetime.now().isoformat(),
                model=model,
                provider=provider,
                tokens_input=tokens_input,
                tokens_output=tokens_output,
                cost=cost,
                success=success,
                error_message=error_message,
            )

            # Update model stats
            if model not in self.usage_data["models"]:
                self.usage_data["models"][model] = {
                    "total_calls": 0,
                    "total_tokens_input": 0,
                    "total_tokens_output": 0,
                    "total_cost": 0.0,
                    "failed_calls": 0,
                }

            model_stats = self.usage_data["models"][model]
            model_stats["total_calls"] += 1
            model_stats["total_tokens_input"] += tokens_input
            model_stats["total_tokens_output"] += tokens_output
            model_stats["total_cost"] += cost
            if not success:
                model_stats["failed_calls"] += 1

            # Update daily stats
            today = datetime.now().strftime("%Y-%m-%d")
            if today not in self.usage_data["daily_stats"]:
                self.usage_data["daily_stats"][today] = {
                    "total_calls": 0,
                    "total_cost": 0.0,
                    "models_used": {},
                }

            daily = self.usage_data["daily_stats"][today]
            daily["total_calls"] += 1
            daily["total_cost"] += cost
            if model not in daily["models_used"]:
                daily["models_used"][model] = {"calls": 0, "cost": 0.0}
            daily["models_used"][model]["calls"] += 1
            daily["models_used"][model]["cost"] += cost

            # Update global total
            self.usage_data["total_calls"] += 1

            self._save_usage()

            # Check threshold
            if self.usage_data["total_calls"] >= USAGE_ALERT_THRESHOLD:
                return (
                    f"⚠️ Usage Alert: {self.usage_data['total_calls']} API calls today. "
                    f"Consider switching to local models to save costs."
                )

            return None

    def get_usage_summary(self) -> str:
        """Get formatted usage summary"""
        if not ENABLE_USAGE_MONITORING:
            return "❌ Usage monitoring is disabled"

        with self.lock:
            summary = []
            summary.append("📊 **Model Usage Summary**")
            summary.append(f"Total API calls: {self.usage_data['total_calls']}")

            # Today's stats
            today = datetime.now().strftime("%Y-%m-%d")
            if today in self.usage_data["daily_stats"]:
                daily = self.usage_data["daily_stats"][today]
                summary.append(f"\n**Today ({today}):**")
                summary.append(f"- Calls: {daily['total_calls']}")
                summary.append(f"- Estimated cost: ${daily['total_cost']:.6f}")
                summary.append(
                    f"- Models used: {', '.join(daily['models_used'].keys())}"
                )

            # Model breakdown
            if self.usage_data["models"]:
                summary.append("\n**By Model:**")
                for model, stats in self.usage_data["models"].items():
                    summary.append(f"\n{model}:")
                    summary.append(f"  - Calls: {stats['total_calls']}")
                    summary.append(
                        f"  - Tokens: {stats['total_tokens_input']} in / {stats['total_tokens_output']} out"
                    )
                    summary.append(f"  - Cost: ${stats['total_cost']:.6f}")
                    if stats["failed_calls"] > 0:
                        summary.append(f"  - Failed: {stats['failed_calls']}")

            return "\n".join(summary)

    def get_model_stats(self, model: str) -> Dict:
        """Get statistics for a specific model"""
        return self.usage_data.get("models", {}).get(model, {})

    def reset_model_stats(self, model: str = None):
        """Reset statistics for a model or all models"""
        with self.lock:
            if model:
                if model in self.usage_data["models"]:
                    del self.usage_data["models"][model]
            else:
                self.usage_data["models"] = {}
                self.usage_data["total_calls"] = 0
            self._save_usage()


# Global usage monitor instance
usage_monitor = UsageMonitor()
