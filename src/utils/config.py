import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    OPENLIST_BASE_URL = os.getenv("OPENLIST_BASE_URL", "https://api.openlist.io")
    OPENLIST_USERNAME = os.getenv("OPENLIST_USERNAME", "admin")
    OPENLIST_PASSWORD = os.getenv("OPENLIST_PASSWORD", "")
    TMDB_API_KEY = os.getenv("TMDB_API_KEY", "")
    DEFAULT_LANGUAGE = "zh-CN"
