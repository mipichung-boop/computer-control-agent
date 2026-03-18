"""
Telegram Bot Main Class
Sets up and runs the Telegram bot
"""

import logging
import asyncio
from telegram.ext import ApplicationBuilder

from config import TELEGRAM_BOT_TOKEN, LOG_LEVEL, LOG_FILE
from bot.handlers import setup_handlers


class TelegramBot:
    """Main Telegram Bot class"""

    def __init__(self):
        self.token = TELEGRAM_BOT_TOKEN
        self.application = None
        self._setup_logging()

    def _setup_logging(self):
        """Setup logging"""
        logging.basicConfig(
            level=getattr(logging, LOG_LEVEL),
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            handlers=[logging.FileHandler(LOG_FILE), logging.StreamHandler()],
        )

    def validate_token(self) -> bool:
        """Check if token is configured"""
        if not self.token or self.token == "YOUR_BOT_TOKEN_HERE":
            logging.error("Telegram Bot Token not configured!")
            logging.error("Please add your token to config.py")
            return False
        return True

    async def start(self):
        """Start the bot"""
        if not self.validate_token():
            print("\n" + "=" * 50)
            print("ERROR: Telegram Bot Token not configured!")
            print("=" * 50)
            print("\nTo get a bot token:")
            print("1. Open Telegram and search for @BotFather")
            print("2. Send /newbot and follow instructions")
            print("3. Copy the token")
            print("4. Edit config.py and set TELEGRAM_BOT_TOKEN")
            print("=" * 50 + "\n")
            return

        print("Starting Computer Control Agent...")
        print(f"Log file: {LOG_FILE}")

        try:
            # Build application
            self.application = ApplicationBuilder().token(self.token).build()

            # Setup handlers
            setup_handlers(self.application)

            print("Bot started successfully!")
            print("Send /start to your bot in Telegram")

            # Run the bot
            await self.application.initialize()
            await self.application.start()
            await self.application.updater.start_polling()

            # Keep running
            while True:
                await asyncio.sleep(1)

        except Exception as e:
            logging.error(f"Bot error: {e}")
            print(f"Bot error: {e}")

    async def stop(self):
        """Stop the bot"""
        if self.application:
            await self.application.stop()
        print("Bot stopped")


async def main():
    """Main entry point"""
    bot = TelegramBot()
    try:
        await bot.start()
    except KeyboardInterrupt:
        print("\nShutting down...")
        await bot.stop()


if __name__ == "__main__":
    asyncio.run(main())
