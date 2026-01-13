"""
Inline keyboards for admin panel.
"""
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def get_admin_keyboard() -> InlineKeyboardMarkup:
    """Create admin panel keyboard."""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="➕ Kino qo'shish", callback_data="admin_add"),
            InlineKeyboardButton(text="🗑️ Kino o'chirish", callback_data="admin_delete")
        ],
        [
            InlineKeyboardButton(text="📋 Kinolar ro'yxati", callback_data="admin_list")
        ]
    ])
    return keyboard


def get_cancel_keyboard() -> InlineKeyboardMarkup:
    """Create cancel button keyboard."""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="❌ Bekor qilish", callback_data="cancel")
        ]
    ])
    return keyboard

