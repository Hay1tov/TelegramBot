"""
Movie lookup handler.
"""
import logging
from aiogram import Router
from aiogram.types import Message
from aiogram.exceptions import TelegramBadRequest

from bot.database.db import Database
from bot.utils.check_sub import check_user_subscription, get_missing_channels
from bot.keyboards.subscribe import get_subscribe_keyboard

logger = logging.getLogger(__name__)

router = Router()
db = Database()


@router.message()
async def handle_movie_code(message: Message):
    """Handle movie code lookup."""
    user_id = message.from_user.id
    
    # Check subscription first
    is_subscribed = await check_user_subscription(message.bot, user_id)
    
    if not is_subscribed:
        missing_channels = await get_missing_channels(message.bot, user_id)
        await message.answer(
            "⚠️ Botdan to'liq foydalanish uchun quyidagi kanallarimizga obuna bo'ling!",
            reply_markup=get_subscribe_keyboard(missing_channels)
        )
        return
    
    # Get code from message
    code = message.text.strip().upper()
    
    # Get movie from database
    movie = await db.get_movie(code)
    
    if not movie:
        await message.answer("❌ Bunday kod topilmadi!")
        return
    
    # Copy message from storage channel
    try:
        await message.bot.copy_message(
            chat_id=message.chat.id,
            from_chat_id=movie.channel_id,
            message_id=movie.message_id,
            caption=movie.title if movie.title else None
        )
        logger.info(f"Movie {code} sent to user {user_id}")
    except TelegramBadRequest as e:
        logger.error(f"Error copying message: {e}")
        await message.answer(
            f"❌ Xatolik yuz berdi. Kino yuborib bo'lmadi.\n"
            f"Kod: {code}\n"
            f"Sarlavha: {movie.title}"
        )
    except Exception as e:
        logger.error(f"Unexpected error sending movie: {e}")
        await message.answer("❌ Xatolik yuz berdi. Iltimos, qayta urinib ko'ring.")
