"""
Configuration module for Telegram bot.
Loads environment variables and provides configuration settings.
"""
import os
from typing import List
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Bot configuration class."""
    
    # Bot token from environment
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "8245768193:AAGLzmVjVscgF_kEcUAfUaMDxGF7Oskc3Q8")
    
    # Admin IDs (comma separated)
    ADMIN_IDS: List[int] = [
        int(admin_id.strip())
        for admin_id in os.getenv("ADMIN_IDS", "5031450105").split(",")
        if admin_id.strip().isdigit()
    ]
    
    # Required channels (comma separated)
    REQUIRED_CHANNELS: List[str] = [
        channel.strip()
        for channel in os.getenv("REQUIRED_CHANNELS", "@PopkornTimeUz").split(",")
        if channel.strip()
    ]
    
    # Movie storage channel (where movies are stored as messages)
    MOVIE_STORAGE_CHANNEL: str = os.getenv("MOVIE_STORAGE_CHANNEL", "t.me/aifhbveurvyevieriyegutjeh")
    
    # Database path
    DATABASE_PATH: str = "bot/database/movies.db"
    
    # Logging level
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    @classmethod
    def validate(cls) -> bool:
        """Validate that required configuration is present."""
        if not cls.BOT_TOKEN:
            raise ValueError("BOT_TOKEN is required in .env file")
        if not cls.ADMIN_IDS:
            raise ValueError("ADMIN_IDS is required in .env file")
        if not cls.REQUIRED_CHANNELS:
            raise ValueError("REQUIRED_CHANNELS is required in .env file")
        if not cls.MOVIE_STORAGE_CHANNEL:
            raise ValueError("MOVIE_STORAGE_CHANNEL is required in .env file")
        return True

