import asyncio
from services.news_service import fetch_news
from utils.logger import logger
import logging

# Forçar log level para DEBUG para ver o motivo dos descartes
from config import settings
settings.LOG_LEVEL = "DEBUG"

async def debug():
    logger.info("=== INICIANDO DEBUG DE NOTÍCIAS ===")
    news = await fetch_news()
    logger.info(f"=== FINALIZADO: {len(news)} notícias aprovadas ===")
    if not news:
        logger.error("Nenhuma notícia passou pelos filtros!")

if __name__ == "__main__":
    asyncio.run(debug())
