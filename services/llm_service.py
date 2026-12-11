"""Text correction and style rewriting service using the Google Gemini API."""

import os
from google import genai
from google.genai import types

from config import GEMINI_API_KEY, GEMINI_MODEL

# Writing-style instructions mapped cleanly instead of using if/elif chains
STYLE_INSTRUCTIONS = {
    "Professional": (
        "Use a clear, polite, workplace-ready tone suitable for emails, "
        "reports, and team communication."
    ),
    "Formal": (
        "Use an elevated, respectful, well-structured tone without slang "
        "or contractions, suitable for official or academic writing."
    ),
    "Casual": (
        "Use a warm, natural, conversational tone while still keeping "
        "grammar and spelling clean."
    ),
    "Simple English": (
        "Use short sentences and plain, everyday words that are easy for "
        "anyone to read and understand."
    ),
}

_PLACEHOLDER_KEY = "your_google_ai_studio_api_key_here"


def _get_api_key() -> str:
    """Return the configured Gemini API key or raise a helpful error."""
    api_key = (os.getenv("GEMINI_API_KEY") or GEMINI_API_KEY).strip()
    if not api_key or api_key == _PLACEHOLDER_KEY:
        raise ValueError(
            "GEMINI_API_KEY is missing. Copy .env.example to .env and add "
            "your Google AI Studio API key."
        )
    return api_key


def _build_system_instruction(style: str) -> str:
    """Build the system instruction for the requested writing style."""
    style_rule = STYLE_INSTRUCTIONS[style]
    return (
        "You are VoicePolish AI, an expert English editor.\n"
        "Your task:\n"
        "1. Fix all grammar, spelling, punctuation, sentence formation, and word-choice errors.\n"
        "2. Preserve the speaker's or writer's exact original meaning—never invent new facts.\n"
        f"3. Rewrite in the '{style}' style: {style_rule}\n"
        "4. Return ONLY the corrected text, with no introductions, quotes, or explanations."
    )


def polish_text(text: str, style: str = "Professional") -> str:
    """Correct and rewrite text in the requested style using Gemini."""
    cleaned_text = text.strip()
    if not cleaned_text:
        raise ValueError("Please provide non-empty text to polish.")

    if style not in STYLE_INSTRUCTIONS:
        valid = ", ".join(STYLE_INSTRUCTIONS)
        raise ValueError(f"Unsupported style '{style}'. Choose from: {valid}.")

    client = genai.Client(api_key=_get_api_key())
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=cleaned_text,
        config=types.GenerateContentConfig(
            system_instruction=_build_system_instruction(style),
            temperature=0.3,
        ),
    )

    polished = (response.text or "").strip()
    if not polished:
        raise RuntimeError("Gemini returned an empty response. Please try again.")
    return polished
