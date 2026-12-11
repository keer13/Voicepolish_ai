"""Speech-to-Text service using local OpenAI Whisper."""

from functools import lru_cache
import whisper

from config import WHISPER_MODEL
from utils.audio_helpers import cleanup_temp_file, save_temp_audio


@lru_cache(maxsize=1)
def _load_model(model_name: str):
    """Load and cache the Whisper model in memory across transcriptions."""
    return whisper.load_model(model_name)


def transcribe_audio(
    audio_bytes: bytes,
    suffix: str = ".wav",
    model_name: str = WHISPER_MODEL,
) -> str:
    """Transcribe raw audio bytes into text using local Whisper."""
    temp_path = save_temp_audio(audio_bytes, suffix=suffix)
    try:
        model = _load_model(model_name)
        # fp16=False prevents half-precision warnings/errors on CPU
        result = model.transcribe(str(temp_path), fp16=False)
        transcript = (result.get("text") or "").strip()
        if not transcript:
            raise ValueError(
                "No speech was detected in the audio. Please try speaking clearly "
                "or uploading a different audio file."
            )
        return transcript
    finally:
        cleanup_temp_file(temp_path)
