import asyncio
from services.news_service import fetch_news
from services.ai_service import generate_summary
from utils.renderer import format_whatsapp_message
from database.db import init_db
from utils.logger import logger

async def test_flow():
    logger.info("Starting Manual Test Flow...")
    
    # Initialize DB
    await init_db()
    
    # 1. Fetch
    news = await fetch_news()
    logger.info(f"Fetched {len(news)} news items.")
    
    if not news:
        logger.warning("No news found. Exiting.")
        return

    # 2. AI
    summary_data = await generate_summary(news)
    logger.info(f"Generated {len(summary_data)} summaries.")
    
    # 3. Render
    final_text = await format_whatsapp_message(summary_data)
    
    print("\n" + "="*50)
    print("FINAL MESSAGE PREVIEW:")
    print("="*50)
    print(final_text)
    print("="*50 + "\n")

if __name__ == "__main__":
    asyncio.run(test_flow())
