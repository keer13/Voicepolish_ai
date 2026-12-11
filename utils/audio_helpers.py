"""Audio file handling and cleanup helpers."""

from pathlib import Path
import tempfile
from typing import Optional


def save_temp_audio(audio_bytes: bytes, suffix: str = ".wav") -> Path:
    """Write raw audio bytes to a temporary file and return its Path."""
    if not audio_bytes:
        raise ValueError("Audio input is empty.")

    normalized_suffix = suffix if suffix.startswith(".") else f".{suffix}"
    with tempfile.NamedTemporaryFile(delete=False, suffix=normalized_suffix) as tmp:
        tmp.write(audio_bytes)
        return Path(tmp.name)


def cleanup_temp_file(file_path: Optional[Path]) -> None:
    """Safely remove a temporary file if it exists."""
    if file_path is None:
        return
    try:
        file_path.unlink(missing_ok=True)
    except OSError:
        # Ignore OS cleanup errors so they never mask the primary result
        pass
