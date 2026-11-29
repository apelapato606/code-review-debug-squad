"""Application configuration with local .env and Streamlit Cloud support."""
import os
from dataclasses import dataclass

import streamlit as st
from dotenv import load_dotenv
from streamlit.errors import StreamlitSecretNotFoundError


# Keep local development behavior: values in .env populate missing environment
# variables before configuration is resolved.
load_dotenv()


@dataclass(frozen=True)
class AppConfig:
    groq_api_key: str
    groq_model: str
    llm_provider: str


def _secret_value(name: str) -> str:
    """Read one Streamlit secret safely when secrets are configured."""
    try:
        value = st.secrets.get(name)
    except (StreamlitSecretNotFoundError, KeyError):
        return ""
    return str(value).strip() if value is not None else ""


def _setting(name: str, default: str = "") -> str:
    """Prefer environment/.env values, then use Streamlit secrets as fallback."""
    value = os.getenv(name, "").strip()
    return value or _secret_value(name) or default


def load_config() -> AppConfig:
    """Resolve supported settings for local runs and Streamlit Community Cloud."""
    return AppConfig(
        groq_api_key=_setting("GROQ_API_KEY"),
        groq_model=_setting("GROQ_MODEL", "openai/gpt-oss-120b"),
        llm_provider=_setting("LLM_PROVIDER", "groq"),
    )
