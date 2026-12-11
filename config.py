"""Application configuration for the FAQ Chatbot."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


class Config:
    """Central application settings."""

    SECRET_KEY = os.getenv("SECRET_KEY", "development-only-change-me")
    FAQ_DATA_PATH = Path(os.getenv("FAQ_DATA_PATH", BASE_DIR / "data" / "faqs.json"))
    SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_THRESHOLD", "0.55"))
    HOST = os.getenv("HOST", "127.0.0.1")
    PORT = int(os.getenv("PORT", "5000"))
    DEBUG = os.getenv("FLASK_DEBUG", "false").lower() in {"1", "true", "yes"}
    JSON_SORT_KEYS = False
