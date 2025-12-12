import aiosqlite
import time
from utils.logger import logger

DB_PATH = "news.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS sent_news (
                url TEXT PRIMARY KEY,
                sent_at REAL
            )
        """)
        await db.commit()
    logger.info("[DB] Database initialized.")

async def is_duplicate(url: str) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT 1 FROM sent_news WHERE url = ?", (url,)) as cursor:
            return await cursor.fetchone() is not None

async def mark_as_sent(url: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT OR REPLACE INTO sent_news (url, sent_at) VALUES (?, ?)", (url, time.time()))
        await db.commit()

async def cleanup_old_entries(hours: int = 24):
    cutoff = time.time() - (hours * 3600)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM sent_news WHERE sent_at < ?", (cutoff,))
        await db.commit()
