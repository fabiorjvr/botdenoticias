from utils.url_shortener import shorten_url
import asyncio

async def format_whatsapp_message(data):
    if not data:
        return "📉 *ATUALIZAÇÃO DE MERCADO*\n\nNenhuma notícia relevante encontrada no momento."

    message = ["📉 *ATUALIZAÇÃO DE MERCADO*\n"]
    
    tasks = [shorten_url(item.get('original_link', '#')) for item in data]
    short_links = await asyncio.gather(*tasks, return_exceptions=False)
    for i, (item, short_link) in enumerate(zip(data, short_links), 1):
        flag = item.get('emoji_flag', '🌍')
        title = item.get('title_pt', 'Sem título')
        summary = item.get('summary_pt', 'Sem resumo')
        card = (
            f"{i}. {title} {flag}\n"
            f"{summary}\n"
            f"👉 {short_link}\n"
        )
        message.append(card)
        
    return "\n".join(message)
