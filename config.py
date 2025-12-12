import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    NEWSDATA_API_KEY = os.getenv("NEWSDATA_API_KEY")
    GNEWS_API_KEY = os.getenv("GNEWS_API_KEY")
    WPP_SERVER_URL = os.getenv("WPP_SERVER_URL", "http://localhost:21465")
    WPP_SESSION = os.getenv("WPP_SESSION", "default")
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

settings = Config()
