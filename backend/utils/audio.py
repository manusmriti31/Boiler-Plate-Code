"""
Audio Utility Functions
=======================
Helper functions for audio format detection, conversion, and
temporary file management used by the STT and TTS services.
"""

import io
import tempfile
import uuid
from pathlib import Path

from pydub import AudioSegment

from utils.logger import get_logger

logger = get_logger(__name__)


def convert_audio_to_wav(audio_bytes: bytes, source_format: str = "webm") -> bytes:
    """
    Convert raw audio bytes from *source_format* into 16-bit mono WAV
    at 16 kHz — the standard input format for Whisper.

    Parameters
    ----------
    audio_bytes : bytes
        Raw audio data (e.g. recorded from the browser as webm/opus).
    source_format : str
        Container format of the input bytes (default ``"webm"``).

    Returns
    -------
    bytes
        WAV-encoded audio data.
    """
    # TODO: Use pydub's AudioSegment.from_file() to load audio_bytes,
    #       then convert to 16kHz, mono, 16-bit sample width,
    #       and export as WAV format bytes.
    # ─── YOUR CODE HERE ──────────────────────────────────────
    pass  # ← Fill in Step 3
    '''
    logger.debug("Converting audio from '%s' to WAV (16 kHz mono).", source_format)
    audio = AudioSegment.from_file(io.BytesIO(audio_bytes), format=source_format)
    audio = audio.set_frame_rate(16_000).set_channels(1).set_sample_width(2)

    wav_buffer = io.BytesIO()
    audio.export(wav_buffer, format="wav")
    return wav_buffer.getvalue()
    '''
    # ─────────────────────────────────────────────────────────


def save_temp_audio(audio_bytes: bytes, extension: str = "wav") -> Path:
    """
    Persist audio bytes to a uniquely-named temporary file and return
    its path.  Callers are responsible for cleanup.

    Parameters
    ----------
    audio_bytes : bytes
        Audio data to write.
    extension : str
        File extension (default ``"wav"``).

    Returns
    -------
    Path
        Absolute path to the saved temporary file.
    """
    # TODO: Import TEMP_AUDIO_DIR from config (late import to avoid circular deps).
    #       Generate a unique filename using uuid.uuid4().hex,
    #       write audio_bytes to that path, and return the Path object.
    # ─── YOUR CODE HERE ──────────────────────────────────────
    pass  # ← Fill in Step 3
    '''
    from config import TEMP_AUDIO_DIR  # late import to avoid circular deps

    filename = f"{uuid.uuid4().hex}.{extension}"
    filepath = TEMP_AUDIO_DIR / filename
    filepath.write_bytes(audio_bytes)
    logger.debug("Saved temporary audio file: %s", filepath)
    return filepath
    '''

    # ─────────────────────────────────────────────────────────


def detect_audio_format(filename: str) -> str:
    """
    Infer audio container format from a filename's extension.

    Parameters
    ----------
    filename : str
        Original filename (e.g. ``"recording.webm"``).

    Returns
    -------
    str
        Lowercase format string (e.g. ``"webm"``, ``"wav"``, ``"mp3"``).
    """
    # TODO: Extract the file extension using Path(filename).suffix,
    #       lowercase it, strip the leading dot, and return it.
    #       Default to "webm" if no extension is found.
    # ─── YOUR CODE HERE ──────────────────────────────────────
    pass  # ← Fill in Step 3
    '''
    ext = Path(filename).suffix.lower().lstrip(".")
    return ext if ext else "webm"
    '''
    # ─────────────────────────────────────────────────────────
