"""
Subscription check handler.
"""
import logging
from aiogram import Router
from aiogram.types import CallbackQuery, Message
from aiogram.exceptions import TelegramBadRequest

from bot.utils.check_sub import check_user_subscription, get_missing_channels
from bot.keyboards.subscribe import get_subscribe_keyboard

logger = logging.getLogger(__name__)

router = Router()


@router.callback_query(lambda c: c.data == "check_subscription")
async def check_subscription(callback: CallbackQuery):
    """Handle subscription check callback."""
    user_id = callback.from_user.id
    
    try:
        # Check if user is subscribed to all channels
        is_subscribed = await check_user_subscription(callback.bot, user_id)
        
        if is_subscribed:
            await callback.answer("✅ Siz barcha kanallarga obuna bo'lgansiz! Endi kino kodini kiriting.", show_alert=True)
            await callback.message.edit_text(
                "Assalomu aleykum {}\nKino kodini kiriting:".format(
                    callback.from_user.first_name or "Foydalanuvchi"
                )
            )
        else:
            missing_channels = await get_missing_channels(callback.bot, user_id)
            await callback.answer("❌ Hali barcha kanallarga obuna bo'lmadingiz.", show_alert=True)
            await callback.message.edit_text(
                "⚠️ Botdan to'liq foydalanish uchun quyidagi kanallarimizga obuna bo'ling!",
                reply_markup=get_subscribe_keyboard(missing_channels)
            )
    except TelegramBadRequest as e:
        logger.error(f"Error checking subscription: {e}")
        await callback.answer("⚠️ Tekshirishda xatolik yuz berdi. Qayta urinib ko'ring.", show_alert=True)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        await callback.answer("⚠️ Xatolik yuz berdi. Qayta urinib ko'ring.", show_alert=True)
