"""
Flask Application — Entry Point
================================
Exposes the Personal AI Agent over a REST API.

Endpoints
---------
- ``GET  /api/health``  — Health check.
- ``POST /api/chat``    — Accept audio, return transcript + response + audio.
"""

from __future__ import annotations

import os
from pathlib import Path

from flask import Flask, jsonify, request, send_file
from flask_cors import CORS

import config
from agent.graph import agent_graph
from services.stt import stt_service
from services.tts import tts_service
from utils.audio import convert_audio_to_wav, detect_audio_format, save_temp_audio
from utils.logger import get_logger

logger = get_logger(__name__)


# ==================================================================
# App Factory
# ==================================================================

def create_app() -> Flask:
    """
    Create and configure the Flask application.

    Returns
    -------
    Flask
        The configured Flask app instance.
    """
    app = Flask(__name__)

    # TODO: Enable CORS for the Next.js frontend.
    #       Use CORS(app, resources={r"/api/*": {"origins": "*"}})
    # ─── YOUR CODE HERE ──────────────────────────────────────
    pass  # ← Fill in Step 14
    '''
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    '''
    # ─────────────────────────────────────────────────────────

    # ------------------------------------------------------------------
    # In-memory conversation history (per-session, non-persistent).
    # In production you'd use a session store or database.
    # ------------------------------------------------------------------
    conversation_history: list[dict] = []

    # ==============================================================
    # Health Check
    # ==============================================================
    @app.route("/api/health", methods=["GET"])
    def health_check():
        """Return a simple status to confirm the API is running."""
        return jsonify({"status": "ok", "model": config.LLM_MODEL})

    # ==============================================================
    # Chat Endpoint
    # ==============================================================
    @app.route("/api/chat", methods=["POST"])
    def chat():
        """
        Accept audio from the frontend, process it through the
        full pipeline, and return the results.

        **Request** (multipart/form-data):
            - ``audio``: Audio file recorded in the browser.

        **Response** (JSON):
            - ``transcript``: STT transcription of the user's speech.
            - ``response_text``: The agent's text reply.
            - ``audio_url``: URL to fetch the TTS audio file.
        """
        # TODO: Implement the full chat pipeline:
        #
        # ----- 1. Receive Audio -----
        # Check if "audio" is in request.files; if not, return 400.
        # Read the audio bytes and detect the format from filename.
        #
        # ----- 2. Convert to WAV -----
        # Use convert_audio_to_wav() to get WAV bytes.
        # Save to a temp file using save_temp_audio().
        #
        # ----- 3. Speech-to-Text -----
        # Use stt_service.transcribe() on the WAV file.
        # Clean up the temp file afterwards.
        # If transcript is empty, return a "didn't catch that" response.
        #
        # ----- 4. Run Agent -----
        # Invoke agent_graph with the initial state:
        #   messages=conversation_history.copy(), user_input=transcript,
        #   documents_context="", tool_calls=[], tool_results=[],
        #   agent_response=""
        # Extract response_text and update conversation_history.
        #
        # ----- 5. Text-to-Speech -----
        # Use tts_service.synthesize() to generate audio.
        # Build the audio_url as "/api/audio/{filename}".
        #
        # Return JSON with transcript, response_text, and audio_url.
        # ─── YOUR CODE HERE ──────────────────────────────────
        pass  # ← Fill in Step 14
        '''
        # ----- 1. Receive Audio -----
        if "audio" not in request.files:
            return jsonify({"error": "No audio file provided."}), 400

        audio_file = request.files["audio"]
        audio_bytes = audio_file.read()
        source_format = detect_audio_format(audio_file.filename or "recording.webm")

        # ----- 2. Convert to WAV -----
        try:
            wav_bytes = convert_audio_to_wav(audio_bytes, source_format)
        except Exception as exc:
            return jsonify({"error": f"Audio conversion failed: {exc}"}), 500

        wav_path = save_temp_audio(wav_bytes, extension="wav")

        # ----- 3. Speech-to-Text -----
        try:
            transcript = stt_service.transcribe(wav_path)
        except Exception as exc:
            return jsonify({"error": f"Transcription failed: {exc}"}), 500
        finally:
            wav_path.unlink(missing_ok=True)

        if not transcript.strip():
            return jsonify({
                "transcript": "", "response_text": "I didn't catch that. Could you try again?",
                "audio_url": None,
            })

        # ----- 4. Run Agent -----
        try:
            result = agent_graph.invoke({
                "messages": conversation_history.copy(),
                "user_input": transcript,
                "documents_context": "", "tool_calls": [], "tool_results": [],
                "agent_response": "",
            })
            response_text = result.get("agent_response", "")
            conversation_history.clear()
            conversation_history.extend(result.get("messages", []))
        except Exception as exc:
            return jsonify({"error": f"Agent error: {exc}"}), 500

        if not response_text:
            response_text = "I'm sorry, I couldn't process that. Could you try again?"

        # ----- 5. Text-to-Speech -----
        try:
            tts_path = tts_service.synthesize(response_text)
            audio_url = f"/api/audio/{tts_path.name}"
        except Exception as exc:
            audio_url = None

        return jsonify({
            "transcript": transcript, "response_text": response_text, "audio_url": audio_url,
        })
        '''
        # ─────────────────────────────────────────────────────

    # ==============================================================
    # Serve TTS Audio Files
    # ==============================================================
    @app.route("/api/audio/<filename>", methods=["GET"])
    def serve_audio(filename: str):
        """Serve a generated TTS audio file."""
        # TODO: Build the filepath from config.TEMP_AUDIO_DIR / filename.
        #       Check if file exists (404 if not).
        #       Determine mimetype ("audio/mpeg" for .mp3, "audio/wav" otherwise).
        #       Use send_file() to return the audio.
        # ─── YOUR CODE HERE ──────────────────────────────────
        pass  # ← Fill in Step 14
        '''
        filepath = config.TEMP_AUDIO_DIR / filename
        if not filepath.exists():
            return jsonify({"error": "Audio file not found."}), 404
        mimetype = "audio/mpeg" if filepath.suffix == ".mp3" else "audio/wav"
        return send_file(str(filepath), mimetype=mimetype)
        '''
        # ─────────────────────────────────────────────────────

    # ==============================================================
    # Reset Conversation
    # ==============================================================
    @app.route("/api/reset", methods=["POST"])
    def reset_conversation():
        """Clear the in-memory conversation history."""
        conversation_history.clear()
        logger.info("Conversation history reset.")
        return jsonify({"status": "reset"})

    return app


# ==================================================================
# Main
# ==================================================================

if __name__ == "__main__":
    app = create_app()
    logger.info(
        "Starting Personal AI Agent backend on port %d …",
        config.FLASK_PORT,
    )
    app.run(
        host="0.0.0.0",
        port=config.FLASK_PORT,
        debug=config.FLASK_DEBUG,
    )
