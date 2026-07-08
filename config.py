import os
from dotenv import load_dotenv

load_dotenv(override=True)


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev")
    APP_ENV = os.getenv("APP_ENV", "development")
    GOOGLE_SHEET_ID = os.getenv("GOOGLE_SHEET_ID", "")
    GOOGLE_SHEET_GID = os.getenv("GOOGLE_SHEET_GID", "0")
    GOOGLE_FORM_URL = os.getenv("GOOGLE_FORM_URL", "#")
    CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "120"))
