"""
Configuration Module
====================
Centralised configuration for the Personal AI Agent backend.
Loads environment variables from `.env` and exposes typed constants
that the rest of the application can import directly.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# ------------------------------------------------------------------
# Load environment variables from the .env file located in the
# same directory as this config module.
# ------------------------------------------------------------------
_ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=_ENV_PATH)


# ==================================================================
# NVIDIA Build API
# ==================================================================
# TODO: Load the NVIDIA API key, base URL, and model name from
#       environment variables using os.getenv().
#       Variables: NVIDIA_API_KEY, NVIDIA_BASE_URL, LLM_MODEL
# ==================================================================
NVIDIA_API_KEY: str = ""       # ← Fill in Step 1
NVIDIA_BASE_URL: str = ""      # ← Fill in Step 1
LLM_MODEL: str = ""            # ← Fill in Step 1
'''
NVIDIA_API_KEY: str = os.getenv("NVIDIA_API_KEY", "")
NVIDIA_BASE_URL: str = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
LLM_MODEL: str = os.getenv("LLM_MODEL", "qwen/qwen3.5-397b-a17b")
'''

# ==================================================================
# ElevenLabs TTS
# ==================================================================
# TODO: Load the ElevenLabs API key from environment variables.
#       Variable: ELEVENLABS_API_KEY
# ==================================================================
ELEVENLABS_API_KEY: str = ""   # ← Fill in Step 1
'''
ELEVENLABS_API_KEY: str = os.getenv("ELEVENLABS_API_KEY", "")
'''

# ==================================================================
# Flask
# ==================================================================
# TODO: Load Flask port (int) and debug mode (bool) from env vars.
#       Variables: FLASK_PORT (default 5000), FLASK_DEBUG (default "false")
# ==================================================================
FLASK_PORT: int = 5000         # ← Fill in Step 1
FLASK_DEBUG: bool = False      # ← Fill in Step 1
'''
FLASK_PORT: int = int(os.getenv("FLASK_PORT", "5000"))
FLASK_DEBUG: bool = os.getenv("FLASK_DEBUG", "false").lower() == "true"
'''

# ==================================================================
# Paths
# ==================================================================
# TODO: Define BASE_DIR, DOCUMENTS_DIR, and TEMP_AUDIO_DIR paths.
#       - BASE_DIR    = directory containing this file
#       - DOCUMENTS_DIR = BASE_DIR / "documents" / "store"
#       - TEMP_AUDIO_DIR = BASE_DIR / "temp_audio"
#       Also ensure both directories exist using mkdir().
# ==================================================================
BASE_DIR: Path = Path(__file__).resolve().parent
DOCUMENTS_DIR: Path = BASE_DIR  # ← Fill in Step 1
TEMP_AUDIO_DIR: Path = BASE_DIR  # ← Fill in Step 1
'''
DOCUMENTS_DIR: Path = BASE_DIR / "documents" / "store"
TEMP_AUDIO_DIR: Path = BASE_DIR / "temp_audio"

DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
TEMP_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
'''
