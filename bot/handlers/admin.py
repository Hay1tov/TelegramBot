"""
Admin panel handlers.
"""
import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.exceptions import TelegramBadRequest

from config import Config
from bot.database.db import Database
from bot.keyboards.inline import get_admin_keyboard, get_cancel_keyboard

logger = logging.getLogger(__name__)

router = Router()
db = Database()


class AddMovieStates(StatesGroup):
    """FSM states for adding a movie."""
    waiting_for_code = State()
    waiting_for_title = State()
    waiting_for_forward = State()


def is_admin(user_id: int) -> bool:
    """Check if user is admin."""
    return user_id in Config.ADMIN_IDS


@router.message(Command("admin"))
async def cmd_admin(message: Message):
    """Handle /admin command."""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Kirish rad etildi. Faqat adminlar uchun.")
        return
    
    admin_text = (
        "🔐 <b>Admin Panel</b>\n\n"
        "Mavjud buyruqlar:\n"
        "• /add - Yangi kino qo'shish\n"
        "• /delete [code] - Kod bo'yicha kino o'chirish\n"
        "• /list - Oxirgi 20 ta kino ro'yxati\n\n"
        "Yoki quyidagi tugmalardan foydalaning:"
    )
    await message.answer(admin_text, reply_markup=get_admin_keyboard(), parse_mode="HTML")


@router.message(Command("add"))
@router.callback_query(lambda c: c.data == "admin_add")
async def cmd_add_movie(message_or_callback: Message | CallbackQuery, state: FSMContext):
    """Start add movie flow."""
    if isinstance(message_or_callback, CallbackQuery):
        message = message_or_callback.message
        await message_or_callback.answer()
    else:
        message = message_or_callback
    
    if not is_admin(message.from_user.id):
        await message.answer("❌ Kirish rad etildi. Faqat adminlar uchun.")
        return
    
    await message.answer(
        "📝 <b>Yangi kino qo'shish</b>\n\n"
        "Kino kodini kiriting (masalan, A123):",
        reply_markup=get_cancel_keyboard(),
        parse_mode="HTML"
    )
    await state.set_state(AddMovieStates.waiting_for_code)


@router.message(AddMovieStates.waiting_for_code)
async def process_code(message: Message, state: FSMContext):
    """Process movie code."""
    # Handle cancel
    if message.text and message.text.strip().lower() == "/cancel":
        await state.clear()
        await message.answer("❌ Operatsiya bekor qilindi.")
        return
    
    code = message.text.strip().upper()
    
    # Check if code already exists
    existing_movie = await db.get_movie(code)
    if existing_movie:
        await message.answer(
            f"⚠️ {code} kodi bilan kino allaqachon mavjud.\n"
            "Boshqa kod kiriting yoki /cancel tugmasini bosing:",
            reply_markup=get_cancel_keyboard()
        )
        return
    
    await state.update_data(code=code)
    await message.answer(
        "✅ Kod saqlandi!\n\n"
        "Endi kino sarlavhasini kiriting:",
        reply_markup=get_cancel_keyboard()
    )
    await state.set_state(AddMovieStates.waiting_for_title)


@router.message(AddMovieStates.waiting_for_title)
async def process_title(message: Message, state: FSMContext):
    """Process movie title."""
    # Handle cancel
    if message.text and message.text.strip().lower() == "/cancel":
        await state.clear()
        await message.answer("❌ Operatsiya bekor qilindi.")
        return
    
    title = message.text.strip()
    await state.update_data(title=title)
    
    storage_channel = Config.MOVIE_STORAGE_CHANNEL
    await message.answer(
        f"✅ Sarlavha saqlandi!\n\n"
        f"Endi kino xabarni <b>{storage_channel}</b> kanalidan botga forward qiling.\n\n"
        f"⚠️ Eslatma: Xabar {storage_channel} kanalidan forward qilinishi kerak!",
        reply_markup=get_cancel_keyboard(),
        parse_mode="HTML"
    )
    await state.set_state(AddMovieStates.waiting_for_forward)


@router.message(AddMovieStates.waiting_for_forward)
async def process_forward(message: Message, state: FSMContext):
    """Process forwarded message."""
    # Handle cancel
    if message.text and message.text.strip().lower() == "/cancel":
        await state.clear()
        await message.answer("❌ Operatsiya bekor qilindi.")
        return
    
    # Check if message is forwarded
    if not message.forward_from_chat:
        await message.answer(
            "⚠️ Iltimos, kino xabarini kanaldan forward qiling!\n\n"
            "Xabar forward qilinmagan. Qayta urinib ko'ring yoki /cancel tugmasini bosing:",
            reply_markup=get_cancel_keyboard()
        )
        return
    
    # Check if forwarded from correct channel
    forwarded_channel_id = message.forward_from_chat.id
    storage_channel_id = Config.MOVIE_STORAGE_CHANNEL
    
    # Try to resolve storage channel ID if it's a username
    resolved_storage_id = None
    try:
        if storage_channel_id.startswith("@"):
            chat = await message.bot.get_chat(storage_channel_id)
            resolved_storage_id = chat.id
        else:
            # Try to parse as integer ID
            try:
                resolved_storage_id = int(storage_channel_id)
            except ValueError:
                # If not a number, try to get chat
                chat = await message.bot.get_chat(storage_channel_id)
                resolved_storage_id = chat.id
    except TelegramBadRequest as e:
        logger.error(f"Error resolving storage channel: {e}")
        await message.answer(
            f"⚠️ Xatolik: Kanal topilmadi.\n"
            f"Qayta urinib ko'ring yoki /cancel tugmasini bosing:",
            reply_markup=get_cancel_keyboard()
        )
        return
    
    # Compare channel IDs (handle negative IDs)
    if resolved_storage_id and forwarded_channel_id != resolved_storage_id:
        await message.answer(
            f"⚠️ Xato kanal!\n\n"
            f"Xabar <b>{Config.MOVIE_STORAGE_CHANNEL}</b> kanalidan forward qilinishi kerak.\n"
            f"Qayta urinib ko'ring yoki /cancel tugmasini bosing:",
            reply_markup=get_cancel_keyboard(),
            parse_mode="HTML"
        )
        return
    
    # Check if forward has message_id
    if not message.forward_from_message_id:
        await message.answer(
            "⚠️ Forward xabarida message_id topilmadi.\n"
            "Qayta urinib ko'ring yoki /cancel tugmasini bosing:",
            reply_markup=get_cancel_keyboard()
        )
        return
    
    # Extract data
    channel_id = str(forwarded_channel_id)
    message_id = message.forward_from_message_id
    data = await state.get_data()
    code = data["code"]
    title = data["title"]
    
    # Save to database
    success = await db.add_movie(
        code=code,
        channel_id=channel_id,
        message_id=message_id,
        title=title
    )
    
    if success:
        await message.answer(
            f"✅ Kino muvaffaqiyatli qo'shildi!\n\n"
            f"Kod: {code}\n"
            f"Sarlavha: {title}\n"
            f"Kanal ID: {channel_id}\n"
            f"Xabar ID: {message_id}"
        )
        logger.info(f"Movie added: {code} by admin {message.from_user.id}")
    else:
        await message.answer(
            "❌ Xatolik yuz berdi. Kino qo'shilmadi.\n"
            "Kod allaqachon mavjud bo'lishi mumkin."
        )
    
    await state.clear()


@router.message(Command("delete"))
async def cmd_delete_movie(message: Message):
    """Handle /delete command."""
    if not is_admin(message.from_user.id):
        await message.answer("❌ Kirish rad etildi. Faqat adminlar uchun.")
        return
    
    # Extract code from command
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("❌ Foydalanish: /delete [code]\nMasalan: /delete A123")
        return
    
    code = parts[1].strip().upper()
    success = await db.delete_movie(code)
    
    if success:
        await message.answer(f"✅ {code} kodi bilan kino muvaffaqiyatli o'chirildi.")
        logger.info(f"Movie deleted: {code} by admin {message.from_user.id}")
    else:
        await message.answer(f"❌ {code} kodi bilan kino topilmadi.")


@router.message(Command("list"))
@router.callback_query(lambda c: c.data == "admin_list")
async def cmd_list_movies(message_or_callback: Message | CallbackQuery):
    """Handle /list command."""
    if isinstance(message_or_callback, CallbackQuery):
        message = message_or_callback.message
        await message_or_callback.answer()
    else:
        message = message_or_callback
    
    if not is_admin(message.from_user.id):
        await message.answer("❌ Kirish rad etildi. Faqat adminlar uchun.")
        return
    
    movies = await db.list_movies(limit=20)
    
    if not movies:
        await message.answer("📋 Bazada kinolar topilmadi.")
        return
    
    movies_text = "📋 <b>Oxirgi 20 ta kino:</b>\n\n"
    for i, movie in enumerate(movies, 1):
        created_date = movie.created_at.strftime('%Y-%m-%d %H:%M') if movie.created_at else 'N/A'
        movies_text += (
            f"{i}. <b>{movie.title}</b>\n"
            f"   Kod: {movie.code}\n"
            f"   Qo'shilgan: {created_date}\n\n"
        )
    
    await message.answer(movies_text, parse_mode="HTML")


@router.callback_query(lambda c: c.data == "admin_delete")
async def callback_delete_movie(callback: CallbackQuery):
    """Handle delete movie callback."""
    await callback.answer()
    if not is_admin(callback.from_user.id):
        await callback.message.answer("❌ Kirish rad etildi. Faqat adminlar uchun.")
        return
    
    await callback.message.answer(
        "🗑️ <b>Kino o'chirish</b>\n\n"
        "Foydalanish: /delete [code]\n"
        "Masalan: /delete A123",
        parse_mode="HTML"
    )


@router.callback_query(lambda c: c.data == "cancel")
async def callback_cancel(callback: CallbackQuery, state: FSMContext):
    """Handle cancel callback."""
    await callback.answer("❌ Bekor qilindi")
    await state.clear()
    try:
        await callback.message.edit_text("❌ Operatsiya bekor qilindi.")
    except:
        await callback.message.answer("❌ Operatsiya bekor qilindi.")
