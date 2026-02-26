"""
Speech-to-Text Service (Whisper)
================================
Uses OpenAI's open-source **Whisper** model (running locally) to
transcribe audio files into text.  This avoids any external API
dependency for speech recognition.
"""

from __future__ import annotations

from pathlib import Path

import whisper

from utils.logger import get_logger

logger = get_logger(__name__)


class WhisperSTTService:
    """
    Local speech-to-text service powered by the ``openai-whisper``
    library.  The model is loaded once on first use and cached for
    subsequent calls.

    Parameters
    ----------
    model_size : str
        Whisper model variant to load. Defaults to ``"base"`` which
        balances accuracy and speed.  Other options:
        ``"tiny"``, ``"small"``, ``"medium"``, ``"large"``.
    """

    def __init__(self, model_size: str = "base") -> None:
        self._model_size = model_size
        self._model: whisper.Whisper | None = None

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _ensure_model_loaded(self) -> whisper.Whisper:
        """Lazy-load the Whisper model on first transcription call."""
        # TODO: Check if self._model is None. If so, load the model
        #       using whisper.load_model(self._model_size) and cache it.
        #       Return the model instance.
        # ─── YOUR CODE HERE ──────────────────────────────────
        pass  # ← Fill in Step 5
        '''
        if self._model is None:
            logger.info("Loading Whisper model '%s' …", self._model_size)
            self._model = whisper.load_model(self._model_size)
            logger.info("Whisper model loaded successfully.")
        return self._model
        '''
        # ─────────────────────────────────────────────────────

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def transcribe(self, audio_path: str | Path) -> str:
        """
        Transcribe an audio file to text.

        Parameters
        ----------
        audio_path : str | Path
            Path to a WAV (or other ffmpeg-supported) audio file.

        Returns
        -------
        str
            The transcribed text.
        """
        # TODO: Convert audio_path to str, load the model using
        #       _ensure_model_loaded(), call model.transcribe(path, fp16=False),
        #       extract the "text" from the result dict, strip it, and return.
        # ─── YOUR CODE HERE ──────────────────────────────────
        pass  # ← Fill in Step 5
        '''
        audio_path = str(audio_path)
        logger.info("Transcribing audio file: %s", audio_path)

        model = self._ensure_model_loaded()
        result = model.transcribe(audio_path, fp16=False)

        transcript: str = result.get("text", "").strip()
        logger.info("Transcription complete (%d characters).", len(transcript))
        return transcript
        '''
        # ─────────────────────────────────────────────────────


# ------------------------------------------------------------------
# Module-level singleton for convenience.
# ------------------------------------------------------------------
stt_service = WhisperSTTService(model_size="base")
