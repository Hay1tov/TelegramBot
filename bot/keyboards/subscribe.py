"""
Inline keyboards for subscription.
"""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import Config


def get_subscribe_keyboard(missing_channels: list = None) -> InlineKeyboardMarkup:
    """
    Create keyboard with subscribe buttons for each channel and check button.
    
    Args:
        missing_channels: List of channels user is not subscribed to
    """
    channels = missing_channels or Config.REQUIRED_CHANNELS
    keyboard_buttons = []
    
    # Add "A'zo bo'lish" button for each channel
    for channel in channels:
        # Handle both @username and numeric ID
        if channel.startswith("@"):
            url = f"https://t.me/{channel.lstrip('@')}"
        elif channel.startswith("-"):
            # Numeric ID (e.g., -1001234567890)
            url = f"https://t.me/c/{channel.lstrip('-')}"
        else:
            # Assume it's a username without @
            url = f"https://t.me/{channel}"
        
        keyboard_buttons.append([
            InlineKeyboardButton(
                text=f"📢 A'zo bo'lish - {channel}",
                url=url
            )
        ])
    
    # Add "Tekshirish" button
    keyboard_buttons.append([
        InlineKeyboardButton(
            text="🔄 Tekshirish",
            callback_data="check_subscription"
        )
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)

