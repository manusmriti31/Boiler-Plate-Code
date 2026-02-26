"""
Text-to-Speech Service (ElevenLabs)
====================================
Uses the **ElevenLabs** REST API for high-quality, natural-sounding
text-to-speech synthesis.

Endpoint: POST https://api.elevenlabs.io/v1/text-to-speech/{voice_id}

The service requires an ElevenLabs API key set in the environment
variable ``ELEVENLABS_API_KEY``.
"""

from __future__ import annotations

import uuid
from pathlib import Path

import requests

import config
from utils.logger import get_logger

logger = get_logger(__name__)

# ------------------------------------------------------------------
# Constants
# ------------------------------------------------------------------
_ELEVENLABS_BASE = "https://api.elevenlabs.io/v1"


class ElevenLabsTTSService:
    """
    Text-to-speech service powered by the ElevenLabs API.

    Parameters
    ----------
    voice_id : str
        The ElevenLabs voice ID to use.  Defaults to ``"JBFqnCBsd6RMkjVDRZzb"``
        (the "George" voice — a warm, natural male voice).
    model_id : str
        The ElevenLabs model to use (default: ``"eleven_multilingual_v2"``).
    output_format : str
        Audio output format (default: ``"mp3_44100_128"``).
    """

    def __init__(
        self,
        voice_id: str = "JBFqnCBsd6RMkjVDRZzb",
        model_id: str = "eleven_multilingual_v2",
        output_format: str = "mp3_44100_128",
    ) -> None:
        self._api_key: str = config.ELEVENLABS_API_KEY
        self._voice_id = voice_id
        self._model_id = model_id
        self._output_format = output_format

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def synthesize(self, text: str) -> Path:
        """
        Convert *text* to speech using ElevenLabs and save as an MP3.

        Parameters
        ----------
        text : str
            The text to convert to speech.

        Returns
        -------
        Path
            Absolute path to the generated MP3 audio file.

        Raises
        ------
        RuntimeError
            If the ElevenLabs API returns a non-2xx status code.
        """
        # TODO: Build the ElevenLabs API URL:
        #       f"{_ELEVENLABS_BASE}/text-to-speech/{self._voice_id}?output_format={self._output_format}"
        #
        # TODO: Set up headers with:
        #       - "xi-api-key": self._api_key
        #       - "Content-Type": "application/json"
        #       - "Accept": "audio/mpeg"
        #
        # TODO: Create the JSON payload with "text" and "model_id".
        #
        # TODO: Send a POST request, check for 200 status.
        #       Save response.content as an MP3 file to config.TEMP_AUDIO_DIR
        #       with a unique name using uuid.uuid4().hex.
        #       Return the Path to the saved file.
        # ─── YOUR CODE HERE ──────────────────────────────────
        pass  # ← Fill in Step 6
        '''
        url = (
            f"{_ELEVENLABS_BASE}/text-to-speech/{self._voice_id}"
            f"?output_format={self._output_format}"
        )

        headers = {
            "xi-api-key": self._api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        }

        payload = {
            "text": text,
            "model_id": self._model_id,
        }

        logger.info(
            "ElevenLabs TTS request: %d chars, voice=%s, model=%s",
            len(text),
            self._voice_id,
            self._model_id,
        )

        response = requests.post(url, headers=headers, json=payload, timeout=30)

        if response.status_code != 200:
            logger.error(
                "ElevenLabs TTS error %d: %s",
                response.status_code,
                response.text[:300],
            )
            raise RuntimeError(
                f"ElevenLabs TTS API returned status {response.status_code}"
            )

        # Save the audio bytes to a temp file.
        filename = f"{uuid.uuid4().hex}.mp3"
        output_path = config.TEMP_AUDIO_DIR / filename
        output_path.write_bytes(response.content)

        logger.info(
            "TTS audio saved: %s (%d bytes)",
            output_path,
            len(response.content),
        )
        return output_path
        '''
        # ─────────────────────────────────────────────────────


# ------------------------------------------------------------------
# Module-level singleton for convenience.
# ------------------------------------------------------------------
tts_service = ElevenLabsTTSService()
