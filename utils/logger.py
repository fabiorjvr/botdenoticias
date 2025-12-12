import sys
from loguru import logger
from config import settings

# Remove default handler
logger.remove()

# Add colored handler for terminal
logger.add(
    sys.stderr,
    format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{function}</cyan> - <level>{message}</level>",
    level=settings.LOG_LEVEL,
    colorize=True
)

# Define custom loggers if needed, but standard logger with prefixes is fine
# Usage: logger.info("[TRIGGER] Message received")
