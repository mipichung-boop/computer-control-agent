"""
Setup Telegram Bot Commands Menu
This creates the command list that appears when you type "/"
"""

import requests
import json

# Your bot token
BOT_TOKEN = "8529703571:AAGa2kG8hpqTLWCK0bfJtyKsO0lYR1-N1aE"

# Define commands
commands = [
    {"command": "start", "description": "Start the bot and show main menu"},
    {"command": "help", "description": "Show help message"},
    {"command": "chat", "description": "Chat with AI assistant"},
    {"command": "screenshot", "description": "Take a screenshot"},
    {"command": "analyze", "description": "Analyze screen with AI"},
    {"command": "system", "description": "Show system status"},
    {"command": "apps", "description": "List running applications"},
    {"command": "open", "description": "Open an application"},
    {"command": "close", "description": "Close an application"},
    {"command": "obs", "description": "Control OBS Studio (start/stop/scene)"},
    {"command": "list", "description": "List directory contents"},
    {"command": "read", "description": "Read a file"},
    {"command": "switchmodel", "description": "Switch AI model"},
    {"command": "usage", "description": "Show model usage statistics"},
    {"command": "config", "description": "Show current configuration"},
]

url = f"https://api.telegram.org/bot{BOT_TOKEN}/setMyCommands"
payload = {"commands": commands}

print("Setting up bot commands menu...")
print(f"URL: {url}")
print(f"Commands: {len(commands)}")

try:
    response = requests.post(url, json=payload, timeout=10)
    result = response.json()

    if result.get("ok"):
        print("\nSUCCESS! Commands menu set up!")
        print("\nNow when you type '/' in Telegram, you'll see:")
        for cmd in commands:
            print(f"  /{cmd['command']} - {cmd['description']}")
    else:
        print(f"\nFailed: {result}")
except Exception as e:
    print(f"\nError: {e}")
