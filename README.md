# Telegram Movie Code Bot

Production-ready Telegram bot built with Python 3.11 and aiogram 3.x for movie code lookup system.

## Features

- 🎬 Movie lookup by code (e.g., A123)
- 📢 Force subscription to multiple required channels
- 🔐 Admin panel with movie management
- 💾 SQLite database storage
- 📝 FSM-based admin flow for adding movies
- 🎨 Inline keyboards for better UX
- 📤 Movies stored as Telegram messages in storage channel

## Project Structure

```
TelegramBot/
├── bot/
│   ├── database/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   └── db.py
│   ├── handlers/
│   │   ├── __init__.py
│   │   ├── start.py
│   │   ├── movie.py
│   │   ├── subscription.py
│   │   └── admin.py
│   ├── keyboards/
│   │   ├── __init__.py
│   │   ├── subscribe.py
│   │   └── inline.py
│   ├── middlewares/
│   │   ├── __init__.py
│   │   └── subscription.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── check_sub.py
│   │   └── logger.py
│   └── __init__.py
├── config.py
├── main.py
├── requirements.txt
├── .env.example
└── README.md
```

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd TelegramBot
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create `.env` file:
```bash
cp .env.example .env
```

4. Edit `.env` file and fill in your credentials:
```env
BOT_TOKEN=your_bot_token_here
ADMIN_IDS=123456789,987654321
REQUIRED_CHANNELS=@channel1,@channel2,@channel3
MOVIE_STORAGE_CHANNEL=@my_movies_channel
LOG_LEVEL=INFO
```

## Running the Bot

```bash
python main.py
```

## Usage

### User Commands

- `/start` - Show welcome message and ask for movie code
- Send a movie code (e.g., `A123`) - Get movie from storage channel

### Admin Commands

- `/admin` - Open admin panel
- `/add` - Add a new movie (interactive flow)
- `/delete [code]` - Delete a movie by code
- `/list` - List last 20 movies

### Admin Flow for Adding Movies

1. Send `/add` command
2. Bot asks for movie code (e.g., A123)
3. Bot asks for movie title
4. Admin forwards the movie message FROM `MOVIE_STORAGE_CHANNEL` to the bot
5. Bot extracts channel_id and message_id from the forwarded message
6. Movie is saved to database with code, title, channel_id, and message_id

### Subscription System

Users must subscribe to ALL required channels before accessing movies:
- Bot checks subscription before allowing movie lookup
- Shows inline keyboard with "A'zo bo'lish" buttons for each channel
- "🔄 Tekshirish" button to re-check subscription
- After subscribing, users can enter movie codes

## Database Schema

```sql
CREATE TABLE movies (
    code TEXT PRIMARY KEY,
    channel_id TEXT NOT NULL,
    message_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

## Configuration

- `BOT_TOKEN` - Your bot token from @BotFather
- `ADMIN_IDS` - Comma-separated list of admin user IDs
- `REQUIRED_CHANNELS` - Comma-separated list of channels users must subscribe to
- `MOVIE_STORAGE_CHANNEL` - Channel where movies are stored as messages (username or ID)
- `LOG_LEVEL` - Logging level (DEBUG, INFO, WARNING, ERROR)

## Important Notes

- **Bot Permissions**: Make sure your bot is an admin in all required channels and the movie storage channel
- **Movie Storage**: Movies are stored as Telegram messages in `MOVIE_STORAGE_CHANNEL`. The bot copies these messages to users.
- **Forward Requirement**: When adding movies, admins must forward messages FROM the storage channel (not copy/paste)
- **Multiple Channels**: Users must subscribe to ALL channels in `REQUIRED_CHANNELS` to access movies
- **Database**: SQLite database is created automatically at `bot/database/movies.db`
- **Logs**: Logs are saved to `bot.log` file

## How It Works

1. **Movie Storage**: Movies are posted as messages in `MOVIE_STORAGE_CHANNEL`
2. **Admin Adds Movie**: Admin uses `/add` to save movie code, title, and message reference
3. **User Requests**: User sends a code (e.g., A123)
4. **Subscription Check**: Bot verifies user is subscribed to all required channels
5. **Movie Delivery**: Bot copies the message from storage channel to user using `copy_message()`

## License

MIT License
