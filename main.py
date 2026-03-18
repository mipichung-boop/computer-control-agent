"""
Computer Control Agent - Main Entry Point

Run this file to start the agent.
"""

import asyncio
import sys
from pathlib import Path

# Add project directory to path
sys.path.insert(0, str(Path(__file__).parent))

from bot.telegram_bot import main

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
