import httpx
from utils.logger import logger

async def shorten_url(url: str) -> str:
    """
    Shortens a URL using TinyURL API.
    Returns the original URL if shortening fails.
    """
    api_url = f"http://tinyurl.com/api-create.php?url={url}"
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(api_url, timeout=5.0)
            response.raise_for_status()
            short_url = response.text.strip()
            if short_url.startswith("http"):
                return short_url
            return url
    except Exception as e:
        logger.warning(f"[SHORTENER] Failed to shorten URL {url}: {e}")
        return url
