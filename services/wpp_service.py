import httpx
from config import settings
from utils.logger import logger

async def send_message(phone: str, message: str):
    url = f"{settings.WPP_SERVER_URL}/api/{settings.WPP_SESSION}/send-message"
    
    payload = {
        "phone": phone,
        "message": message,
        "isGroup": False # Default to false, but logic might need to adjust if phone is a group ID
    }
    
    # Simple heuristic: Group IDs usually contain '-' or are longer/different format
    # But WPPConnect usually handles 'phone' as the chat ID (whether group or private)
    # So we just pass the ID we received.
    
    logger.info(f"[WPP] Sending message to {phone}...")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, timeout=30.0)
            response.raise_for_status()
            logger.success(f"[WPP] Message sent to {phone}")
            return response.json()
    except Exception as e:
        logger.error(f"[WPP] Error sending message: {e}")
        return None
