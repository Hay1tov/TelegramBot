"""
Start command handler.
"""
import logging
from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command

from bot.utils.check_sub import check_user_subscription
from bot.keyboards.subscribe import get_subscribe_keyboard

logger = logging.getLogger(__name__)

router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message):
    """Handle /start command."""
    user_id = message.from_user.id
    username = message.from_user.first_name or "Foydalanuvchi"
    
    # Check subscription
    is_subscribed = await check_user_subscription(message.bot, user_id)
    
    if not is_subscribed:
        from bot.utils.check_sub import get_missing_channels
        missing_channels = await get_missing_channels(message.bot, user_id)
        
        welcome_text = (
            f"Assalomu aleykum {username}\n\n"
            "⚠️ Botdan to'liq foydalanish uchun quyidagi kanallarimizga obuna bo'ling!"
        )
        await message.answer(
            welcome_text,
            reply_markup=get_subscribe_keyboard(missing_channels)
        )
    else:
        welcome_text = (
            f"Assalomu aleykum {username}\n"
            "Kino kodini kiriting:"
        )
        await message.answer(welcome_text)
