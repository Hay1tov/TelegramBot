"""
Middleware to check user subscription to channels.
"""
from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery
import logging

from bot.utils.check_sub import check_user_subscription, get_missing_channels
from bot.keyboards.subscribe import get_subscribe_keyboard

logger = logging.getLogger(__name__)


class SubscriptionMiddleware(BaseMiddleware):
    """Middleware to check if user is subscribed to all required channels."""
    
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        """Check subscription before processing handler."""
        # Skip subscription check for admin commands and callback queries
        if isinstance(event, Message):
            if event.text:
                text = event.text.lower()
                # Skip admin commands and start
                if any(text.startswith(cmd) for cmd in ["/admin", "/start", "/add", "/delete", "/list", "/cancel"]):
                    return await handler(event, data)
        
        if isinstance(event, CallbackQuery):
            if event.data:
                # Skip subscription check and admin callbacks
                if event.data.startswith("check_subscription") or \
                   event.data.startswith("admin_") or \
                   event.data == "cancel":
                    return await handler(event, data)
        
        # Check subscription for movie lookup (non-command messages)
        if isinstance(event, Message) and event.text and not event.text.startswith("/"):
            user_id = event.from_user.id
            
            # Check if user is subscribed to all channels
            is_subscribed = await check_user_subscription(event.bot, user_id)
            
            if not is_subscribed:
                missing_channels = await get_missing_channels(event.bot, user_id)
                await event.answer(
                    "⚠️ Botdan to'liq foydalanish uchun quyidagi kanallarimizga obuna bo'ling!",
                    reply_markup=get_subscribe_keyboard(missing_channels)
                )
                return
        
        return await handler(event, data)
