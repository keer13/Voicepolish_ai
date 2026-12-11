"""Central configuration for VoicePolish AI."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Base directory of the project
BASE_DIR = Path(__file__).resolve().parent

# Load variables from .env into the environment
load_dotenv(BASE_DIR / ".env")

# API Keys
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Model defaults
GEMINI_MODEL = "gemini-2.5-flash"
WHISPER_MODEL = "base"
DEFAULT_TTS_VOICE = "en-US-AriaNeural"

# Supabase PostgreSQL database
DATABASE_URL = os.getenv("DATABASE_URL", "")

# Supported writing styles
WRITING_STYLES = [
    "Professional",
    "Formal",
    "Casual",
    "Simple English",
]
