"""
Subscription checking utility.
"""
import logging
from typing import List
from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest

from config import Config

logger = logging.getLogger(__name__)


async def check_user_subscription(bot: Bot, user_id: int, channels: List[str] = None) -> bool:
    """
    Check if user is subscribed to all required channels.
    
    Args:
        bot: Bot instance
        user_id: User ID to check
        channels: List of channel IDs/usernames to check (defaults to REQUIRED_CHANNELS)
    
    Returns:
        True if user is subscribed to all channels, False otherwise
    """
    channels_to_check = channels or Config.REQUIRED_CHANNELS
    
    if not channels_to_check:
        return True
    
    for channel in channels_to_check:
        try:
            chat_member = await bot.get_chat_member(channel, user_id)
            # Check if user is a member (member, administrator, or creator)
            if chat_member.status not in ["member", "administrator", "creator"]:
                logger.info(f"User {user_id} is not subscribed to {channel}")
                return False
        except TelegramBadRequest as e:
            logger.error(f"Error checking subscription to {channel}: {e}")
            # If bot doesn't have permission, assume user is not subscribed
            return False
        except Exception as e:
            logger.error(f"Unexpected error checking subscription to {channel}: {e}")
            return False
    
    return True


async def get_missing_channels(bot: Bot, user_id: int, channels: List[str] = None) -> List[str]:
    """
    Get list of channels user is not subscribed to.
    
    Args:
        bot: Bot instance
        user_id: User ID to check
        channels: List of channel IDs/usernames to check (defaults to REQUIRED_CHANNELS)
    
    Returns:
        List of channel IDs/usernames user is not subscribed to
    """
    channels_to_check = channels or Config.REQUIRED_CHANNELS
    missing_channels = []
    
    if not channels_to_check:
        return missing_channels
    
    for channel in channels_to_check:
        try:
            chat_member = await bot.get_chat_member(channel, user_id)
            if chat_member.status not in ["member", "administrator", "creator"]:
                missing_channels.append(channel)
        except TelegramBadRequest:
            # If bot doesn't have permission, assume user is not subscribed
            missing_channels.append(channel)
        except Exception as e:
            logger.error(f"Error checking subscription to {channel}: {e}")
            missing_channels.append(channel)
    
    return missing_channels

