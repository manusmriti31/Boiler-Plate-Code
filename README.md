# Personal AI Voice Agent

A modular personal AI assistant with a **voice-first** interface.

| Layer | Tech Stack |
|-------|------------|
| **Frontend** | Next.js 16, TypeScript, Framer Motion, Tailwind CSS |
| **Backend** | Flask, LangGraph, NVIDIA Build API (Qwen 3.5) |
| **STT** | OpenAI Whisper (local, offline) |
| **TTS** | ElevenLabs (cloud API) |
| **Memory** | Flat-file Markdown documents (RAG) |

## Quick Start

### Backend

```bash
cd backend
pip install -r requirements.txt
python app.py
```

The Flask API starts on `http://localhost:5000`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000` in your browser.

## Architecture

```
User speaks → Browser records audio (WebM)
  → POST /api/chat (audio blob)
    → Whisper STT → transcript
    → LangGraph Agent (RAG context + tools)
      → NVIDIA Qwen 3.5 (LLM)
      → write_to_document tool (if needed)
    → ElevenLabs TTS → audio file
  ← { transcript, response_text, audio_url }
← Browser plays TTS audio + shows transcript
```

## Project Structure

```
Personal Assistant/
├── backend/
│   ├── app.py              # Flask entry point
│   ├── config.py           # Environment variables
│   ├── services/           # NVIDIA LLM, Whisper STT, ElevenLabs TTS
│   ├── agent/              # LangGraph state graph
│   ├── tools/              # Extensible tool system
│   ├── documents/          # Markdown document store + RAG
│   └── utils/              # Logger, audio helpers
│
├── frontend/
│   └── src/
│       ├── app/            # Next.js App Router (page, layout, globals)
│       ├── components/     # VoiceOrb, TranscriptOverlay
│       ├── hooks/          # useAudioRecorder
│       └── lib/            # API client
│
└── README.md
```

## Environment Variables

Copy `backend/.env.example` → `backend/.env` and fill in your API keys.

| Variable | Description |
|----------|-------------|
| `NVIDIA_API_KEY` | NVIDIA Build API key |
| `NVIDIA_BASE_URL` | API base URL (default: `https://integrate.api.nvidia.com/v1`) |
| `LLM_MODEL` | LLM model ID (default: `qwen/qwen3.5-397b-a17b`) |
| `ELEVENLABS_API_KEY` | ElevenLabs TTS API key |
| `FLASK_PORT` | Backend port (default: `5000`) |
