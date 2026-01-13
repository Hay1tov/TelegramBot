"""
Database operations using aiosqlite.
"""
import aiosqlite
import logging
import os
from typing import Optional, List
from datetime import datetime

from config import Config
from bot.database.models import Movie

logger = logging.getLogger(__name__)


class Database:
    """Database manager for movie operations."""
    
    def __init__(self, db_path: str = None):
        """Initialize database connection."""
        self.db_path = db_path or Config.DATABASE_PATH
    
    async def init_db(self):
        """Initialize database and create tables if they don't exist."""
        try:
            # Create directory if it doesn't exist
            db_dir = os.path.dirname(self.db_path)
            if db_dir and not os.path.exists(db_dir):
                os.makedirs(db_dir, exist_ok=True)
            
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("""
                    CREATE TABLE IF NOT EXISTS movies (
                        code TEXT PRIMARY KEY,
                        channel_id TEXT NOT NULL,
                        message_id INTEGER NOT NULL,
                        title TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                await db.commit()
                logger.info("Database initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
            raise
    
    async def add_movie(
        self,
        code: str,
        channel_id: str,
        message_id: int,
        title: str
    ) -> bool:
        """Add a new movie to the database."""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("""
                    INSERT INTO movies (code, channel_id, message_id, title, created_at)
                    VALUES (?, ?, ?, ?, ?)
                """, (code, channel_id, message_id, title, datetime.now()))
                await db.commit()
                logger.info(f"Movie added: {code}")
                return True
        except aiosqlite.IntegrityError:
            logger.warning(f"Movie with code {code} already exists")
            return False
        except Exception as e:
            logger.error(f"Error adding movie: {e}")
            return False
    
    async def get_movie(self, code: str) -> Optional[Movie]:
        """Get a movie by code."""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute(
                    "SELECT * FROM movies WHERE code = ?", (code,)
                ) as cursor:
                    row = await cursor.fetchone()
                    if row:
                        return Movie(
                            code=row["code"],
                            channel_id=row["channel_id"],
                            message_id=row["message_id"],
                            title=row["title"],
                            created_at=datetime.fromisoformat(row["created_at"]) if row["created_at"] else None
                        )
                    return None
        except Exception as e:
            logger.error(f"Error getting movie: {e}")
            return None
    
    async def delete_movie(self, code: str) -> bool:
        """Delete a movie by code."""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute("DELETE FROM movies WHERE code = ?", (code,))
                await db.commit()
                deleted = cursor.rowcount > 0
                if deleted:
                    logger.info(f"Movie deleted: {code}")
                else:
                    logger.warning(f"Movie not found: {code}")
                return deleted
        except Exception as e:
            logger.error(f"Error deleting movie: {e}")
            return False
    
    async def list_movies(self, limit: int = 20) -> List[Movie]:
        """List movies ordered by creation date (newest first)."""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                db.row_factory = aiosqlite.Row
                async with db.execute(
                    "SELECT * FROM movies ORDER BY created_at DESC LIMIT ?", (limit,)
                ) as cursor:
                    rows = await cursor.fetchall()
                    return [
                        Movie(
                            code=row["code"],
                            channel_id=row["channel_id"],
                            message_id=row["message_id"],
                            title=row["title"],
                            created_at=datetime.fromisoformat(row["created_at"]) if row["created_at"] else None
                        )
                        for row in rows
                    ]
        except Exception as e:
            logger.error(f"Error listing movies: {e}")
            return []
