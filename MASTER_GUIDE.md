# 🎯 Personal AI Agent — Seminar Build Guide
# ============================================
# Follow these steps in order to complete the backend.
# The frontend is already complete — no changes needed.
#
# ⏱️  Estimated time: ~90 minutes of coding
# 📁  Each step tells you exactly WHICH FILE and WHERE to add code.


---

## 🔧 Step 0: Environment Setup (5 min)

> Do this before writing any code.

### 0a. Create Python Virtual Environment
```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux
pip install -r requirements.txt
```

### 0b. Create `.env` file
```bash
copy .env.example .env
```
Then edit `.env` and paste your real API keys:
- `NVIDIA_API_KEY` — Get from https://build.nvidia.com
- `ELEVENLABS_API_KEY` — Get from https://elevenlabs.io

### 0c. Install Frontend
```bash
cd frontend
npm install
```


---

## 📝 Step 1: Configuration — `backend/config.py`

**What**: Load all environment variables so the rest of the app can use them.

**Find the TODO comments and replace with:**

```python
# ==================================================================
# NVIDIA Build API
# ==================================================================
NVIDIA_API_KEY: str = os.getenv("NVIDIA_API_KEY", "")
NVIDIA_BASE_URL: str = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
LLM_MODEL: str = os.getenv("LLM_MODEL", "qwen/qwen3.5-397b-a17b")

# ==================================================================
# ElevenLabs TTS
# ==================================================================
ELEVENLABS_API_KEY: str = os.getenv("ELEVENLABS_API_KEY", "")

# ==================================================================
# Flask
# ==================================================================
FLASK_PORT: int = int(os.getenv("FLASK_PORT", "5000"))
FLASK_DEBUG: bool = os.getenv("FLASK_DEBUG", "false").lower() == "true"

# ==================================================================
# Paths
# ==================================================================
BASE_DIR: Path = Path(__file__).resolve().parent
DOCUMENTS_DIR: Path = BASE_DIR / "documents" / "store"
TEMP_AUDIO_DIR: Path = BASE_DIR / "temp_audio"

# Ensure critical directories exist at import time.
DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
TEMP_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
```

**Why**: `os.getenv()` reads from the `.env` file. The `Path` objects give us
clean, cross-platform directory references. `mkdir()` ensures folders exist.


---

## 📝 Step 2: Logger — `backend/utils/logger.py`

**What**: Build a reusable logger so every module can log messages uniformly.

**Find the TODO and replace `pass` with:**

```python
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    logger.setLevel(level)
```

**Why**: We check `logger.handlers` to avoid adding duplicate handlers if
`get_logger()` is called multiple times for the same module. The format
includes timestamp, level, module name, and the message.


---

## 📝 Step 3: Audio Utilities — `backend/utils/audio.py`

**What**: Audio conversion (WebM→WAV), temp file saving, format detection.

### 3a. `convert_audio_to_wav()` — Replace `pass` with:
```python
    logger.debug("Converting audio from '%s' to WAV (16 kHz mono).", source_format)
    audio = AudioSegment.from_file(io.BytesIO(audio_bytes), format=source_format)
    audio = audio.set_frame_rate(16_000).set_channels(1).set_sample_width(2)

    wav_buffer = io.BytesIO()
    audio.export(wav_buffer, format="wav")
    return wav_buffer.getvalue()
```

### 3b. `save_temp_audio()` — Replace `pass` with:
```python
    from config import TEMP_AUDIO_DIR  # late import to avoid circular deps

    filename = f"{uuid.uuid4().hex}.{extension}"
    filepath = TEMP_AUDIO_DIR / filename
    filepath.write_bytes(audio_bytes)
    logger.debug("Saved temporary audio file: %s", filepath)
    return filepath
```

### 3c. `detect_audio_format()` — Replace `pass` with:
```python
    ext = Path(filename).suffix.lower().lstrip(".")
    return ext if ext else "webm"
```

**Why**: The browser records in WebM/Opus format. Whisper needs WAV at 16kHz mono.
`pydub` handles the conversion. We use `uuid4` for unique temp filenames.


---

## 📝 Step 4: NVIDIA LLM Service — `backend/services/nvidia_llm.py`

**What**: Wrapper to call the NVIDIA Build chat-completions API.

### 4a. `__init__()` headers — Replace `self._headers = {}` with:
```python
        self._headers: dict[str, str] = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
```

### 4b. `chat()` method — Replace `pass` with:
```python
        payload: dict[str, Any] = {
            "model": self._model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "top_p": 0.95,
            "stream": False,
            "chat_template_kwargs": {"enable_thinking": False},
        }

        # Only include tools when provided.
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"

        logger.info(
            "Sending chat request to NVIDIA Build (model=%s, msgs=%d).",
            self._model,
            len(messages),
        )

        response = requests.post(
            _CHAT_ENDPOINT,
            headers=self._headers,
            json=payload,
            timeout=120,
        )

        if response.status_code != 200:
            logger.error(
                "NVIDIA LLM API error %d: %s",
                response.status_code,
                response.text,
            )
            raise RuntimeError(
                f"NVIDIA LLM API returned status {response.status_code}: "
                f"{response.text}"
            )

        data = response.json()
        assistant_message = data["choices"][0]["message"]
        logger.debug("LLM response received (content length=%d).",
                      len(assistant_message.get("content") or ""))
        return assistant_message
```

**Why**: This follows the OpenAI-compatible API format. We use `stream: False`
for simplicity. The `tools` parameter is only added when we have tool schemas,
since some models behave differently with an empty tools array.


---

## 📝 Step 5: STT Service — `backend/services/stt.py`

**What**: Local speech-to-text using OpenAI Whisper.

### 5a. `_ensure_model_loaded()` — Replace `pass` with:
```python
        if self._model is None:
            logger.info("Loading Whisper model '%s' …", self._model_size)
            self._model = whisper.load_model(self._model_size)
            logger.info("Whisper model loaded successfully.")
        return self._model
```

### 5b. `transcribe()` — Replace `pass` with:
```python
        audio_path = str(audio_path)
        logger.info("Transcribing audio file: %s", audio_path)

        model = self._ensure_model_loaded()
        result = model.transcribe(audio_path, fp16=False)

        transcript: str = result.get("text", "").strip()
        logger.info("Transcription complete (%d characters).", len(transcript))
        return transcript
```

**Why**: Whisper runs entirely locally — no API key needed. We lazy-load the
model (only on first call) to speed up server startup. `fp16=False` avoids
GPU issues on CPU-only machines.


---

## 📝 Step 6: TTS Service — `backend/services/tts.py`

**What**: Cloud text-to-speech using ElevenLabs API.

### `synthesize()` — Replace `pass` with:
```python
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
```

**Why**: ElevenLabs returns raw MP3 bytes. We save them to `temp_audio/` with
a unique name and return the path so Flask can serve the file later.


---

## 📝 Step 7: Document Manager — `backend/documents/manager.py`

**What**: CRUD operations for the flat-file Markdown document store.

### 7a. `_ensure_defaults_exist()` — Replace `pass` with:
```python
        defaults = {
            "user_details": (
                "# User Details\n\n"
                "_Personal information about the user._\n"
            ),
            "tasks": (
                "# Tasks\n\n"
                "_To-do items and tasks the user wants to track._\n"
            ),
            "memory": (
                "# Memory\n\n"
                "_Things the assistant should remember._\n"
            ),
        }
        for doc_name, template in defaults.items():
            path = self._doc_path(doc_name)
            if not path.exists():
                path.write_text(template, encoding="utf-8")
                logger.info("Created default document: %s", path)
```

### 7b. `read()` — Replace `pass` with:
```python
        self._validate_name(name)
        path = self._doc_path(name)
        content = path.read_text(encoding="utf-8")
        logger.debug("Read document '%s' (%d chars).", name, len(content))
        return content
```

### 7c. `write()` — Replace `pass` with:
```python
        self._validate_name(name)
        path = self._doc_path(name)

        if mode == "replace":
            path.write_text(content, encoding="utf-8")
            msg = f"Replaced contents of '{name}'."
        else:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
            entry = f"\n\n---\n_Added on {timestamp}_\n\n{content}\n"
            with path.open("a", encoding="utf-8") as fh:
                fh.write(entry)
            msg = f"Appended to '{name}'."

        logger.info(msg)
        return msg
```

### 7d. `read_all()` — Replace `pass` with:
```python
        return {name: self.read(name) for name in VALID_DOCUMENTS}
```

**Why**: The document store is just Markdown files on disk. Simple, but effective
for a personal assistant. The `append` mode adds timestamped entries so the
assistant builds up knowledge over time.


---

## 📝 Step 8: RAG Module — `backend/documents/rag.py`

**What**: Build the context string that gets injected into the LLM prompt.

### `build_context_prompt()` — Replace `pass` with:
```python
    all_docs = doc_manager.read_all()

    sections: list[str] = []
    for doc_name, content in all_docs.items():
        sections.append(
            f"=== Document: {doc_name} ===\n{content}\n"
        )

    context = "\n".join(sections)
    logger.debug(
        "Built RAG context from %d documents (%d chars total).",
        len(all_docs),
        len(context),
    )
    return context
```

**Why**: This is our "RAG" layer. Because the documents are small, we just dump
everything into the prompt (full-content injection). No vector database needed!


---

## 📝 Step 9: Tool Base — `backend/tools/base.py`

**What**: The extensible tool registry + base class.

### 9a. `to_openai_schema()` — Replace `pass` with:
```python
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }
```

### 9b. `register_tool()` — Replace `pass` with:
```python
    _TOOL_REGISTRY[tool.name] = tool
    logger.info("Registered tool: '%s'", tool.name)
```

**Why**: The OpenAI tool schema format is what NVIDIA Build API expects.
The registry pattern lets us add new tools just by creating new files.


---

## 📝 Step 10: Write Document Tool — `backend/tools/write_document.py`

**What**: The tool that lets the AI save information to documents.

### `execute()` — Replace `pass` with:
```python
        document_name: str = kwargs["document_name"]
        content: str = kwargs["content"]
        mode: str = kwargs.get("mode", "append")

        logger.info(
            "Tool 'write_to_document' invoked: doc='%s', mode='%s', "
            "content_length=%d",
            document_name,
            mode,
            len(content),
        )

        result = doc_manager.write(name=document_name, content=content, mode=mode)
        return result
```

**Why**: This tool bridges the LLM and the document store. When the AI decides
it needs to remember something, it calls this tool with the doc name and content.


---

## 📝 Step 11: Agent Prompts — `backend/agent/prompts.py`

**What**: Build the system message that shapes the assistant's personality.

### `build_system_message()` — Replace `pass` with:
```python
    return {
        "role": "system",
        "content": SYSTEM_PROMPT.format(context=context),
    }
```

**Why**: The `{context}` placeholder in SYSTEM_PROMPT gets filled with the
RAG context (all the user's documents). This gives the LLM access to stored info.


---

## 📝 Step 12: Agent Graph — Nodes — `backend/agent/graph.py`

**What**: The core LangGraph nodes that process each step.

### 12a. `retrieve_context()` — Replace `pass` with:
```python
    logger.info("Node: retrieve_context")
    context = build_context_prompt()
    return {**state, "documents_context": context}
```

### 12b. `invoke_llm()` — Replace `pass` with:
```python
    logger.info("Node: invoke_llm")

    # --- Build message list ---
    system_msg = build_system_message(state.get("documents_context", ""))
    messages: list[dict[str, Any]] = [system_msg]

    # Append conversation history.
    messages.extend(state.get("messages", []))

    # Append the current user input.
    user_input = state.get("user_input", "")
    if user_input:
        messages.append({"role": "user", "content": user_input})

    # Append any tool results from a previous loop iteration.
    for tool_result in state.get("tool_results", []):
        messages.append(tool_result)

    # --- Call LLM ---
    tool_schemas = get_all_tool_schemas()
    response = llm_service.chat(messages=messages, tools=tool_schemas or None)

    # --- Parse response ---
    tool_calls = response.get("tool_calls", [])
    content = response.get("content", "") or ""

    # Update conversation history with the assistant message.
    updated_messages = list(state.get("messages", []))
    if user_input:
        updated_messages.append({"role": "user", "content": user_input})
    updated_messages.append({
        "role": "assistant",
        "content": content,
        **({"tool_calls": tool_calls} if tool_calls else {}),
    })

    return {
        **state,
        "messages": updated_messages,
        "tool_calls": tool_calls,
        "tool_results": [],          # reset for this iteration
        "agent_response": content,
        "user_input": "",            # consumed
    }
```

### 12c. `execute_tools()` — Replace `pass` with:
```python
    logger.info("Node: execute_tools")

    tool_calls = state.get("tool_calls", [])
    tool_results: list[dict[str, Any]] = []

    for tc in tool_calls:
        func = tc.get("function", {})
        tool_name = func.get("name", "")
        tool_id = tc.get("id", "")

        # Parse arguments (may be a JSON string or already a dict).
        raw_args = func.get("arguments", "{}")
        if isinstance(raw_args, str):
            try:
                args = json.loads(raw_args)
            except json.JSONDecodeError:
                args = {}
        else:
            args = raw_args

        logger.info("Executing tool '%s' with args: %s", tool_name, args)
        tool = get_tool(tool_name)

        if tool is None:
            result = f"Error: tool '{tool_name}' not found."
            logger.warning(result)
        else:
            try:
                result = tool.execute(**args)
            except Exception as exc:
                result = f"Error executing tool '{tool_name}': {exc}"
                logger.exception(result)

        tool_results.append({
            "role": "tool",
            "tool_call_id": tool_id,
            "name": tool_name,
            "content": result,
        })

    return {
        **state,
        "tool_calls": [],        # consumed
        "tool_results": tool_results,
    }
```

**Why**: These three nodes form the agent's brain:
1. `retrieve_context` loads the user's documents
2. `invoke_llm` calls the AI model with everything it needs
3. `execute_tools` runs any tools the AI wants to use


---

## 📝 Step 13: Agent Graph — Routing & Assembly — `backend/agent/graph.py`

### 13a. `should_execute_tools()` — Replace `pass` with:
```python
    if state.get("tool_calls"):
        return "execute_tools"
    return "generate_response"
```

### 13b. `build_agent_graph()` — Replace `pass` with:
```python
    graph = StateGraph(AgentState)

    # --- Add nodes ---
    graph.add_node("retrieve_context", retrieve_context)
    graph.add_node("invoke_llm", invoke_llm)
    graph.add_node("execute_tools", execute_tools)
    graph.add_node("generate_response", generate_response)

    # --- Define edges ---
    graph.set_entry_point("retrieve_context")
    graph.add_edge("retrieve_context", "invoke_llm")

    # Conditional: tool calls → execute → re-invoke LLM; else → done.
    graph.add_conditional_edges(
        "invoke_llm",
        should_execute_tools,
        {
            "execute_tools": "execute_tools",
            "generate_response": "generate_response",
        },
    )
    graph.add_edge("execute_tools", "invoke_llm")   # loop back
    graph.add_edge("generate_response", END)

    compiled = graph.compile()
    logger.info("Agent graph compiled successfully.")
    return compiled
```

**Why**: The graph defines the execution flow:
```
retrieve_context → invoke_llm → [has tools?]
                                    ├─ YES → execute_tools → invoke_llm (loop)
                                    └─ NO  → generate_response → END
```
This loop lets the AI call multiple tools before giving a final answer.


---

## 📝 Step 14: Flask App — `backend/app.py`

**What**: Wire everything together in the Flask REST API.

### 14a. CORS setup — Replace `pass` (under the CORS TODO) with:
```python
    CORS(app, resources={r"/api/*": {"origins": "*"}})
```

### 14b. `chat()` endpoint — Replace `pass` with:
```python
        # ----- 1. Receive Audio -----
        if "audio" not in request.files:
            return jsonify({"error": "No audio file provided."}), 400

        audio_file = request.files["audio"]
        audio_bytes = audio_file.read()
        source_format = detect_audio_format(audio_file.filename or "recording.webm")

        logger.info(
            "Received audio: %d bytes, format=%s",
            len(audio_bytes),
            source_format,
        )

        # ----- 2. Convert to WAV -----
        try:
            wav_bytes = convert_audio_to_wav(audio_bytes, source_format)
        except Exception as exc:
            logger.exception("Audio conversion failed.")
            return jsonify({"error": f"Audio conversion failed: {exc}"}), 500

        wav_path = save_temp_audio(wav_bytes, extension="wav")

        # ----- 3. Speech-to-Text -----
        try:
            transcript = stt_service.transcribe(wav_path)
        except Exception as exc:
            logger.exception("STT failed.")
            return jsonify({"error": f"Transcription failed: {exc}"}), 500
        finally:
            # Clean up the temp input file.
            wav_path.unlink(missing_ok=True)

        if not transcript.strip():
            return jsonify({
                "transcript": "",
                "response_text": "I didn't catch that. Could you try again?",
                "audio_url": None,
            })

        logger.info("Transcript: '%s'", transcript)

        # ----- 4. Run Agent -----
        try:
            result = agent_graph.invoke({
                "messages": conversation_history.copy(),
                "user_input": transcript,
                "documents_context": "",
                "tool_calls": [],
                "tool_results": [],
                "agent_response": "",
            })

            response_text = result.get("agent_response", "")
            # Update the global conversation history.
            conversation_history.clear()
            conversation_history.extend(result.get("messages", []))

        except Exception as exc:
            logger.exception("Agent invocation failed.")
            return jsonify({"error": f"Agent error: {exc}"}), 500

        if not response_text:
            response_text = "I'm sorry, I couldn't process that. Could you try again?"

        logger.info("Agent response: '%s'", response_text[:100])

        # ----- 5. Text-to-Speech -----
        try:
            tts_path = tts_service.synthesize(response_text)
            audio_url = f"/api/audio/{tts_path.name}"
        except Exception as exc:
            logger.exception("TTS failed.")
            audio_url = None

        return jsonify({
            "transcript": transcript,
            "response_text": response_text,
            "audio_url": audio_url,
        })
```

### 14c. `serve_audio()` endpoint — Replace `pass` with:
```python
        filepath = config.TEMP_AUDIO_DIR / filename
        if not filepath.exists():
            return jsonify({"error": "Audio file not found."}), 404
        mimetype = "audio/mpeg" if filepath.suffix == ".mp3" else "audio/wav"
        return send_file(str(filepath), mimetype=mimetype)
```

**Why**: This is where everything comes together:
1. **Receive** audio from the frontend
2. **Convert** WebM → WAV for Whisper
3. **Transcribe** speech to text
4. **Run the agent** (RAG context + LLM + tools)
5. **Synthesize** the response as speech
6. **Return** everything to the frontend


---

## 🚀 Step 15: Run It!

### Start the Backend
```bash
cd backend
venv\Scripts\activate
python app.py
```
You should see: `Starting Personal AI Agent backend on port 5000 …`

### Start the Frontend
```bash
cd frontend
npm run dev
```
Open http://localhost:3000

### Test It
1. Click the **orb** — it starts listening (turns red)
2. **Speak** something like "My name is John, remember that"
3. Click the orb again — it processes and speaks back
4. Say "What's my name?" — it should remember!


---

## 🏗️ Architecture Summary

```
┌─────────────────────────────────────────────────────────┐
│                    FRONTEND (Next.js)                    │
│  page.tsx → VoiceOrb + TranscriptOverlay                │
│  useAudioRecorder.ts → MediaRecorder API                │
│  api.ts → POST /api/chat                                │
└────────────────────────┬────────────────────────────────┘
                         │  Audio Blob (WebM)
                         ▼
┌─────────────────────────────────────────────────────────┐
│                    BACKEND (Flask)                       │
│                                                         │
│  app.py  ─→  audio.py (convert WebM→WAV)                │
│          ─→  stt.py (Whisper: speech→text)               │
│          ─→  agent/graph.py (LangGraph)                  │
│               │                                         │
│               ├── retrieve_context (RAG: read docs)      │
│               ├── invoke_llm (NVIDIA Qwen 3.5)           │
│               ├── execute_tools (write_to_document)      │
│               └── generate_response                      │
│          ─→  tts.py (ElevenLabs: text→speech)            │
│                                                         │
│  documents/store/  ─── user_details.md                   │
│                    ─── tasks.md                           │
│                    ─── memory.md                          │
└─────────────────────────────────────────────────────────┘
```


---

## 📂 File Completion Checklist

| # | File | What to Add |
|---|------|-------------|
| 1 | `config.py` | Environment variable loading + path definitions |
| 2 | `utils/logger.py` | StreamHandler with formatted output |
| 3 | `utils/audio.py` | Audio conversion, temp file saving, format detection |
| 4 | `services/nvidia_llm.py` | HTTP headers + chat API call logic |
| 5 | `services/stt.py` | Whisper model loading + transcription |
| 6 | `services/tts.py` | ElevenLabs API call + MP3 file saving |
| 7 | `documents/manager.py` | Default docs creation, read, write, read_all |
| 8 | `documents/rag.py` | Build context prompt from all documents |
| 9 | `tools/base.py` | OpenAI schema serialization + tool registration |
| 10 | `tools/write_document.py` | Extract kwargs and call doc_manager.write() |
| 11 | `agent/prompts.py` | Format system prompt with context |
| 12 | `agent/graph.py` (nodes) | retrieve_context, invoke_llm, execute_tools |
| 13 | `agent/graph.py` (graph) | Routing logic + graph assembly |
| 14 | `app.py` | CORS + chat endpoint + audio serving |

**Total: 14 steps → fully working AI voice assistant!** 🎉
