import os
from dotenv import load_dotenv

load_dotenv()

# 로컬: .env → os.getenv / 배포: Streamlit Cloud 등 → st.secrets
def _get_secret(key: str, default: str = "") -> str:
    try:
        import streamlit as st
        if hasattr(st, "secrets") and key in st.secrets:
            return str(st.secrets.get(key, default))
    except Exception:
        pass
    return os.getenv(key, default)


class Settings:
    GEMINI_API_KEY = _get_secret("GEMINI_API_KEY")
    GEMINI_MODEL = _get_secret("GEMINI_MODEL", "gemini-2.5-flash")
    GOOGLE_SHEET_ID = _get_secret("GOOGLE_SHEET_ID")
    CREDENTIALS_JSON_PATH = os.getenv("CREDENTIALS_JSON_PATH", "credentials.json")


settings = Settings()
