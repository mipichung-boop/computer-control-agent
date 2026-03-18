"""
Configuration file for Computer Control Agent
Copy this file to config.py and fill in your API keys and settings
"""

import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent
LOGS_DIR = BASE_DIR / "logs"

# Create logs directory if not exists
LOGS_DIR.mkdir(exist_ok=True)

# ==========================================
# SECURITY SETTINGS
# ==========================================

# Your Telegram User ID (numeric)
# Get it from @userinfobot or @getidsbot on Telegram
ALLOWED_USER_ID = 123456789  # TODO: Replace with your actual Telegram ID

# Security settings
BLOCKED_PATHS = [
    "C:\\Windows",
    "C:\\Program Files",
    "C:\\Program Files (x86)",
    "C:\\ProgramData",
    "C:\\$Recycle.Bin",
    "C:\\System Volume Information",
    os.path.expandvars("%SYSTEMROOT%"),
    os.path.expandvars("%WINDIR%"),
]

CONFIRM_RISKY_ACTIONS = True

# ==========================================
# TELEGRAM BOT SETTINGS
# ==========================================

# Your Telegram Bot Token (from @BotFather)
TELEGRAM_BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"  # TODO: Replace with your bot token

# ==========================================
# AI MODEL SETTINGS
# ==========================================

MODELS = {
    # Cloud Models (NVIDIA API)
    "kimi": {
        "name": "Kimi K2.5",
        "type": "cloud",
        "provider": "nvidia",
        "model_id": "moonshotai/kimi-k2.5",
        "endpoint": "https://integrate.api.nvidia.com/v1/chat/completions",
        "temperature": 0.7,
        "max_tokens": 4096,
        "vision_capable": True,
    },
    "nemotron": {
        "name": "Nemotron",
        "type": "cloud",
        "provider": "nvidia",
        "model_id": "nvidia/llama-3.1-nemotron-70b-instruct",
        "endpoint": "https://integrate.api.nvidia.com/v1/chat/completions",
        "temperature": 0.7,
        "max_tokens": 4096,
        "vision_capable": False,
    },
    "llama3": {
        "name": "Llama 3.1",
        "type": "cloud",
        "provider": "nvidia",
        "model_id": "meta/llama-3.1-70b-instruct",
        "endpoint": "https://integrate.api.nvidia.com/v1/chat/completions",
        "temperature": 0.7,
        "max_tokens": 4096,
        "vision_capable": False,
    },
    "glm5": {
        "name": "GLM-5",
        "type": "cloud",
        "provider": "nvidia",
        "model_id": "z-ai/glm5",
        "endpoint": "https://integrate.api.nvidia.com/v1/chat/completions",
        "temperature": 1,
        "max_tokens": 16384,
        "vision_capable": False,
    },
    # Local Models (Ollama)
    "qwen": {
        "name": "Qwen 3.5",
        "type": "local",
        "provider": "ollama",
        "model_id": "qwen3.5:4b",
        "endpoint": "http://localhost:11434/api/generate",
        "temperature": 0.7,
        "max_tokens": 4096,
        "vision_capable": True,
    },
}

# Default model configuration
DEFAULT_PRIMARY_MODEL = "glm5"
DEFAULT_FALLBACK_MODEL = "qwen"
SCREENSHOT_MODEL = "qwen"

# Current model settings
PRIMARY_MODEL = os.getenv("PRIMARY_MODEL", DEFAULT_PRIMARY_MODEL)
FALLBACK_MODEL = os.getenv("FALLBACK_MODEL", DEFAULT_FALLBACK_MODEL)

# ==========================================
# API KEYS
# ==========================================

# NVIDIA API Key (for Kimi and other cloud models)
NVIDIA_API_KEY = "YOUR_NVIDIA_API_KEY_HERE"  # TODO: Replace with your NVIDIA API key

# ==========================================
# USAGE MONITORING SETTINGS
# ==========================================

ENABLE_USAGE_MONITORING = True
USAGE_LOG_FILE = LOGS_DIR / "model_usage.json"
USAGE_ALERT_THRESHOLD = 100
USAGE_RESET_INTERVAL = "daily"

# Rate limiting (requests per minute)
RATE_LIMITS = {
    "kimi": 10,
    "nemotron": 10,
    "llama3": 10,
    "glm5": 10,
}

# ==========================================
# OLLAMA SETTINGS
# ==========================================

OLLAMA_HOST = "http://localhost:11434"
OLLAMA_TIMEOUT = 120

# ==========================================
# OBS WEBSOCKET SETTINGS
# ==========================================

OBS_WEBSOCKET_HOST = "127.0.0.1"
OBS_WEBSOCKET_PORT = 4455
OBS_WEBSOCKET_PASSWORD = ""  # Leave empty if no password

# ==========================================
# APP CONFIGURATIONS
# ==========================================

APPS = {
    "zoom": {
        "exe": "Zoom.exe",
        "paths": [
            os.path.expandvars("%APPDATA%\\Zoom\\bin\\Zoom.exe"),
            "C:\\Program Files\\Zoom\\bin\\Zoom.exe",
            "C:\\Program Files (x86)\\Zoom\\bin\\Zoom.exe",
        ],
    },
    "obs": {
        "exe": "obs64.exe",
        "paths": [
            os.path.expandvars("%PROGRAMFILES%\\obs-studio\\bin\\64bit\\obs64.exe"),
            "C:\\Program Files\\obs-studio\\bin\\64bit\\obs64.exe",
            "C:\\Program Files (x86)\\obs-studio\\bin\\64bit\\obs64.exe",
            os.path.expandvars("%LOCALAPPDATA%\\Programs\\obs-studio\\bin\\64bit\\obs64.exe"),
        ],
    },
    "ftnn": {
        "exe": "FTNN.exe",
        "paths": [],
    },
}

# ==========================================
# LOGGING SETTINGS
# ==========================================

LOG_LEVEL = "INFO"
LOG_FILE = LOGS_DIR / "agent.log"
MAX_LOG_SIZE = 10 * 1024 * 1024
LOG_BACKUP_COUNT = 5

# ==========================================
# UTILITY FUNCTIONS
# ==========================================

def is_path_blocked(path: str) -> bool:
    """Check if a path is in the blocked list"""
    path_lower = path.lower()
    for blocked in BLOCKED_PATHS:
        if path_lower.startswith(blocked.lower()):
            return True
    return False


def get_model_config(model_key: str) -> dict:
    """Get configuration for a specific model"""
    return MODELS.get(model_key, MODELS[DEFAULT_PRIMARY_MODEL])


def get_available_models() -> dict:
    """Get all available models with their current status"""
    available = {}
    for key, config in MODELS.items():
        if config["type"] == "local":
            available[key] = {**config, "status": "available"}
        else:
            available[key] = {**config, "status": "available"}
    return available
