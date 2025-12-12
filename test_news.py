import asyncio
from services.news_service import fetch_news
from utils.logger import logger

async def main():
    logger.info("==== TESTE DE BUSCA DE NOTÍCIAS ====")
    items = await fetch_news()
    logger.info(f"TOTAL: {len(items)}")
    for i, it in enumerate(items[:10], 1):
        logger.info(f"{i}. {it.get('title')} | {it.get('source_id')} | {it.get('link')}")

if __name__ == "__main__":
    asyncio.run(main())
