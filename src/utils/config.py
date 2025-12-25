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

    # LLM Configuration
    LLM_API_KEY = os.getenv("LLM_API_KEY", "")
    LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
    LLM_MODEL = os.getenv("LLM_MODEL", "gpt-3.5-turbo")
