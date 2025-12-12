from fastapi import FastAPI, Request, BackgroundTasks
from pydantic import BaseModel
from contextlib import asynccontextmanager
from utils.logger import logger
import time
from database.db import init_db, mark_as_sent
from services.news_service import fetch_news
from services.ai_service import generate_summary
from utils.renderer import format_whatsapp_message
from services.wpp_service import send_message

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(lifespan=lifespan)

class WebhookPayload(BaseModel):
    event: str | None = None
    session: str | None = None
    phone: str | None = None
    response: str | None = None
    # Add other fields as per WPPConnect webhook schema if needed
    # Usually we get 'event', 'session', 'payload' or similar structure
    # For simplicity, we'll accept dict and parse manually in the handler if schema varies

async def process_update_command(phone: str):
    t0 = time.perf_counter()
    logger.info(f"[TRIGGER] Processing 'atualiza ai' for {phone}")
    news = await fetch_news()
    if not news:
        logger.error(f"[FAIL] Nenhuma notícia aprovada para {phone}")
        await send_message(phone, "📉 *ATUALIZAÇÃO DE MERCADO*\n\nNão encontrei notícias relevantes no momento.")
        return
    t1 = time.perf_counter()
    summary_data = await generate_summary(news)
    t2 = time.perf_counter()
    # Deterministic fallback if LLM yields no items
    if not summary_data:
        fallback = []
        for n in news[:10]:
            link = n.get("link") or "#"
            title = n.get("title") or "Sem título"
            desc = n.get("description") or title
            flag = "🇧🇷" if ".br" in (link or "") else ("🇺🇸" if ".com" in (link or "") else "🌍")
            fallback.append({
                "emoji_flag": flag,
                "title_pt": title,
                "summary_pt": desc,
                "original_link": link
            })
        final_text = await format_whatsapp_message(fallback)
    else:
        final_text = await format_whatsapp_message(summary_data)
    t3 = time.perf_counter()
    await send_message(phone, final_text)
    logger.success(f"[SUCCESS] Mensagem enviada para {phone}")
    for item in news:
        if item.get("link"):
            await mark_as_sent(item.get("link"))
    t4 = time.perf_counter()
    logger.info(f"[METRICS] fetch={t1-t0:.2f}s llm={t2-t1:.2f}s render={t3-t2:.2f}s send={t4-t3:.2f}s total={t4-t0:.2f}s")

@app.post("/webhook")
async def webhook(request: Request, background_tasks: BackgroundTasks):
    try:
        data = await request.json()
        
        # Log raw payload for debugging (optional, can be noisy)
        # logger.debug(f"[WEBHOOK] Payload: {data}")
        
        # WPPConnect structure varies by version, but usually:
        # { "event": "onMessage", "response": { "body": "atualiza ai", "from": "5511999999999@c.us", ... } }
        
        event = data.get("event")
        if event != "onMessage":
            return {"status": "ignored"}
            
        response = data.get("response", {})
        if not response:
            return {"status": "ignored"}
            
        body = response.get("body", "").strip()
        sender = response.get("from", "")
        
        if body.lower() == "atualiza ai":
            logger.info(f"[TRIGGER] Command received from {sender}")
            background_tasks.add_task(process_update_command, sender)
            return {"status": "processing"}
            
        return {"status": "ignored"}
        
    except Exception as e:
        logger.error(f"[WEBHOOK] Error processing request: {e}")
        return {"status": "error"}

@app.get("/")
async def root():
    return {"status": "NewsBot Economy is running"}

# Inicialização do servidor
if __name__ == "__main__":
    import uvicorn
    import sys
    import traceback
    
    try:
        logger.info("🚀 Iniciando NewsBot Economy...")
        uvicorn.run(
            "main:app",
            host="127.0.0.1",
            port=8000,
            log_level="info",
            reload=True,
            access_log=True
        )
    except Exception as e:
        logger.error(f"❌ ERRO CRÍTICO AO INICIAR SERVIDOR: {e}")
        traceback.print_exc()
        sys.exit(1)
