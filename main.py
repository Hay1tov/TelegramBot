"""
Main entry point for the Telegram bot.
"""
import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import Config
from bot.database.db import Database
from bot.handlers import start, movie, subscription, admin
from bot.middlewares.subscription import SubscriptionMiddleware
from bot.utils.logger import setup_logger

# Setup logger
logger = setup_logger(__name__)


async def main():
    """Main function to start the bot."""
    bot = None
    try:
        # Validate configuration
        Config.validate()
        logger.info("Configuration validated successfully")
        
        # Initialize database
        db = Database()
        await db.init_db()
        logger.info("Database initialized")
        
        # Initialize bot and dispatcher
        bot = Bot(token=Config.BOT_TOKEN)
        dp = Dispatcher(storage=MemoryStorage())
        
        # Register middlewares
        dp.message.middleware(SubscriptionMiddleware())
        dp.callback_query.middleware(SubscriptionMiddleware())
        
        # Register routers
        dp.include_router(start.router)
        dp.include_router(subscription.router)
        dp.include_router(admin.router)
        dp.include_router(movie.router)  # Register last to catch all messages
        
        logger.info("Bot started successfully")
        
        # Start polling
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
        
    except Exception as e:
        logger.error(f"Error starting bot: {e}", exc_info=True)
        sys.exit(1)
    finally:
        if bot:
            await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")

