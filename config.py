
"""Central configuration for VoicePolish AI."""

import os
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv

# Base directory
BASE_DIR = Path(__file__).resolve().parent

# Load local environment variables
load_dotenv(BASE_DIR / ".env")


def get_setting(key, default=""):
    """Read settings from environment variables or Streamlit secrets."""
    value = os.getenv(key)

    if value:
        return value

    try:
        return st.secrets.get(key, default)
    except Exception:
        return default


# API Keys
GEMINI_API_KEY = get_setting("GEMINI_API_KEY")

# Database
DATABASE_URL = get_setting("DATABASE_URL")

# Model defaults
GEMINI_MODEL = "gemini-2.5-flash"
WHISPER_MODEL = "base"
DEFAULT_TTS_VOICE = "en-US-AriaNeural"

# Supported writing styles
WRITING_STYLES = [
    "Professional",
    "Formal",
    "Casual",
    "Simple English",
]
