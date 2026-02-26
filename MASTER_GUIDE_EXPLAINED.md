# 🎯 Personal AI Agent — Seminar Build Guide (With Explanations)
# ================================================================
# This guide includes syntax breakdowns and concept explanations
# so you can teach each piece during the seminar.
#
# ⏱️  Estimated time: ~2 hours (coding + explaining)


---

## 🔧 Step 0: Environment Setup (5 min)

```bash
cd backend
python -m venv venv          # Creates an isolated Python environment
venv\Scripts\activate        # Activates it (Windows)
pip install -r requirements.txt  # Installs all dependencies
```

```bash
copy .env.example .env       # Create your local env file
# Edit .env → paste your NVIDIA_API_KEY and ELEVENLABS_API_KEY
```

```bash
cd frontend
npm install                  # Installs Node.js dependencies
```

> **💡 Concept: Virtual Environments**
> A `venv` isolates your project's Python packages from system-wide ones.
> Without it, installing packages could break other projects.
> `requirements.txt` lists exact versions so everyone gets the same setup.


---

## 📝 Step 1: Configuration — `backend/config.py`

**Goal**: Create a central place for all settings. Every other file imports from here.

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

### 🔍 Syntax & Concepts Explained

| Code | Explanation |
|------|-------------|
| `os.getenv("KEY", "default")` | Reads an environment variable. If not found, uses the default value. This keeps secrets out of code. |
| `: str` / `: int` / `: bool` | **Type hints** — they tell Python (and developers) what type each variable holds. Python doesn't enforce these, but they help readability. |
| `int(os.getenv(...))` | `os.getenv` always returns a string. We wrap it in `int()` to convert `"5000"` → `5000`. |
| `.lower() == "true"` | Converts `"True"`, `"TRUE"`, `"true"` all to `True`. A common pattern for boolean env vars. |
| `Path(__file__).resolve().parent` | `__file__` = current file's path. `.resolve()` = absolute path. `.parent` = the directory containing this file. |
| `BASE_DIR / "documents" / "store"` | The `/` operator on `Path` objects joins paths. Much cleaner than `os.path.join()`. |
| `.mkdir(parents=True, exist_ok=True)` | Creates the directory. `parents=True` creates intermediate dirs. `exist_ok=True` doesn't error if it already exists. |

> **💡 Concept: Why `.env` files?**
> API keys are secrets. We never put them in code (which goes to Git).
> Instead, we store them in `.env` files (which are in `.gitignore`).
> `python-dotenv` loads them into the environment at runtime.


---

## 📝 Step 2: Logger — `backend/utils/logger.py`

**Goal**: Create a reusable logger that every module imports.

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

### 🔍 Syntax & Concepts Explained

| Code | Explanation |
|------|-------------|
| `logging.getLogger(name)` | Gets or creates a logger with the given name. Using `__name__` means each module gets its own named logger. |
| `if not logger.handlers` | Guard against adding duplicate handlers. If `get_logger()` is called twice for the same module, we don't want double output. |
| `StreamHandler(sys.stdout)` | Sends log messages to the terminal (stdout). Other options: `FileHandler` (to a file), `NullHandler` (discard). |
| `%(asctime)s` | Format placeholder — inserts the timestamp. |
| `%(levelname)-8s` | Inserts the level (DEBUG, INFO, etc.). `-8s` means left-aligned, padded to 8 characters for neat columns. |
| `%(name)s` | Inserts the logger name (the module that's logging). |
| `logger.setLevel(level)` | Only messages at this level or above will be shown. DEBUG < INFO < WARNING < ERROR < CRITICAL. |

> **💡 Concept: Why structured logging?**
> When debugging a running server, you need to know WHEN something happened,
> WHERE in the code it happened, and WHAT happened. The format string gives all three.
> Example output: `2026-02-26 10:30:15 | INFO     | services.stt | Transcription complete (42 characters).`


---

## 📝 Step 3: Audio Utilities — `backend/utils/audio.py`

**Goal**: Convert browser audio (WebM) to WAV format for Whisper, and manage temp files.

### 3a. `convert_audio_to_wav()`
```python
    logger.debug("Converting audio from '%s' to WAV (16 kHz mono).", source_format)
    audio = AudioSegment.from_file(io.BytesIO(audio_bytes), format=source_format)
    audio = audio.set_frame_rate(16_000).set_channels(1).set_sample_width(2)

    wav_buffer = io.BytesIO()
    audio.export(wav_buffer, format="wav")
    return wav_buffer.getvalue()
```

### 3b. `save_temp_audio()`
```python
    from config import TEMP_AUDIO_DIR  # late import to avoid circular deps

    filename = f"{uuid.uuid4().hex}.{extension}"
    filepath = TEMP_AUDIO_DIR / filename
    filepath.write_bytes(audio_bytes)
    logger.debug("Saved temporary audio file: %s", filepath)
    return filepath
```

### 3c. `detect_audio_format()`
```python
    ext = Path(filename).suffix.lower().lstrip(".")
    return ext if ext else "webm"
```

### 🔍 Syntax & Concepts Explained

| Code | Explanation |
|------|-------------|
| `io.BytesIO(audio_bytes)` | Wraps raw bytes in a file-like object. Libraries like `pydub` expect file-like objects, not raw bytes. Think of it as a "virtual file in memory". |
| `AudioSegment.from_file(...)` | `pydub`'s way to load audio. It can read many formats (WebM, MP3, WAV, etc.) using FFmpeg under the hood. |
| `.set_frame_rate(16_000)` | Sets audio to 16,000 Hz (16 kHz). Whisper expects this rate. The `_` in `16_000` is just for readability (Python ignores it). |
| `.set_channels(1)` | Converts stereo (2 channels) to mono (1 channel). Whisper works with mono audio. |
| `.set_sample_width(2)` | 2 bytes = 16-bit audio. Standard for speech processing. |
| `wav_buffer.getvalue()` | Extracts the raw bytes from the BytesIO buffer after export. |
| `uuid.uuid4().hex` | Generates a random unique ID like `"a1b2c3d4e5f6..."`. Ensures no filename collisions. |
| `from config import TEMP_AUDIO_DIR` | **Late import** — placed inside the function to avoid circular imports (config → audio → config). |
| `.suffix.lower().lstrip(".")` | `.suffix` returns `".webm"`. `.lower()` normalizes case. `.lstrip(".")` removes the dot → `"webm"`. |

> **💡 Concept: Why convert to WAV?**
> Browsers record in WebM/Opus (compressed, efficient for streaming).
> Whisper needs raw WAV (uncompressed, easy to process).
> WAV at 16kHz mono is the "standard" for speech recognition models.


---

## 📝 Step 4: NVIDIA LLM Service — `backend/services/nvidia_llm.py`

**Goal**: Talk to the NVIDIA cloud API to get AI responses.

### 4a. Headers
```python
        self._headers: dict[str, str] = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
```

### 4b. `chat()` method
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

        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"

        logger.info(
            "Sending chat request to NVIDIA Build (model=%s, msgs=%d).",
            self._model, len(messages),
        )

        response = requests.post(
            _CHAT_ENDPOINT, headers=self._headers,
            json=payload, timeout=120,
        )

        if response.status_code != 200:
            logger.error("NVIDIA LLM API error %d: %s",
                         response.status_code, response.text)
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

### 🔍 Syntax & Concepts Explained

| Code | Explanation |
|------|-------------|
| `f"Bearer {self._api_key}"` | **f-string** — Python's string interpolation. `Bearer` is the HTTP auth scheme. The API key proves who we are. |
| `"Content-Type": "application/json"` | Tells the server we're sending JSON data in the request body. |
| `dict[str, Any]` | Type hint saying "a dictionary with string keys and values of any type". `Any` comes from the `typing` module. |
| `"temperature": 0.6` | Controls randomness. 0 = deterministic (always same answer). 1 = creative/random. 0.6 is a good balance. |
| `"top_p": 0.95` | **Nucleus sampling** — only considers tokens whose cumulative probability is within 95%. Avoids very unlikely (weird) outputs. |
| `"stream": False` | Get the complete response at once (not word-by-word). Simpler to implement. |
| `"tool_choice": "auto"` | Lets the AI decide whether to use a tool or just reply directly. Other options: `"none"` (never use tools), `"required"` (must use a tool). |
| `requests.post(url, headers=..., json=...)` | Sends an HTTP POST request. `json=payload` automatically serializes the dict and sets Content-Type. |
| `timeout=120` | Wait max 120 seconds for a response. Without this, a slow API could hang your server forever. |
| `data["choices"][0]["message"]` | The OpenAI API format always returns a `choices` array. We take the first (and usually only) choice's `message`. |
| `raise RuntimeError(...)` | Throws an exception that stops execution. The caller can catch it with `try/except`. |

> **💡 Concept: OpenAI-Compatible API**
> NVIDIA Build uses the same API format as OpenAI (messages, tools, choices).
> This is an industry standard — code written for one works with the other.
> The `messages` list is the conversation: `[{role: "system", ...}, {role: "user", ...}, {role: "assistant", ...}]`


---

## 📝 Step 5: STT Service — `backend/services/stt.py`

**Goal**: Convert speech audio to text using OpenAI's Whisper model (runs locally).

### 5a. `_ensure_model_loaded()`
```python
        if self._model is None:
            logger.info("Loading Whisper model '%s' …", self._model_size)
            self._model = whisper.load_model(self._model_size)
            logger.info("Whisper model loaded successfully.")
        return self._model
```

### 5b. `transcribe()`
```python
        audio_path = str(audio_path)
        logger.info("Transcribing audio file: %s", audio_path)

        model = self._ensure_model_loaded()
        result = model.transcribe(audio_path, fp16=False)

        transcript: str = result.get("text", "").strip()
        logger.info("Transcription complete (%d characters).", len(transcript))
        return transcript
```

### 🔍 Syntax & Concepts Explained

| Code | Explanation |
|------|-------------|
| `self._model: whisper.Whisper \| None = None` | Type hint: the model is either a Whisper object or `None` (before loading). The `\|` is Python 3.10+ union syntax. |
| **Lazy loading pattern** | We don't load the model at startup (it's slow ~2-5 sec). Instead, we load on the first `transcribe()` call and cache it in `self._model`. Subsequent calls are instant. |
| `whisper.load_model("base")` | Downloads (first time) and loads the Whisper model. `"base"` is ~140MB. Options: `tiny` (39MB, fast), `small` (244MB), `medium` (769MB), `large` (1.5GB, most accurate). |
| `fp16=False` | Disables half-precision floating point. Required on CPU (GPU supports fp16 for speed). |
| `result.get("text", "")` | Safely gets the `"text"` key. If it doesn't exist, returns `""` instead of crashing. |
| `.strip()` | Removes leading/trailing whitespace from the transcript. |

> **💡 Concept: Local vs Cloud AI**
> Whisper runs entirely on YOUR machine — no API key, no internet, no cost.
> ElevenLabs TTS is cloud-based — better quality, but needs internet + API key.
> This mix shows both approaches in one project.


---

## 📝 Step 6: TTS Service — `backend/services/tts.py`

**Goal**: Convert the AI's text response into natural speech using ElevenLabs.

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

        logger.info("ElevenLabs TTS request: %d chars, voice=%s, model=%s",
                     len(text), self._voice_id, self._model_id)

        response = requests.post(url, headers=headers, json=payload, timeout=30)

        if response.status_code != 200:
            logger.error("ElevenLabs TTS error %d: %s",
                         response.status_code, response.text[:300])
            raise RuntimeError(
                f"ElevenLabs TTS API returned status {response.status_code}"
            )

        filename = f"{uuid.uuid4().hex}.mp3"
        output_path = config.TEMP_AUDIO_DIR / filename
        output_path.write_bytes(response.content)

        logger.info("TTS audio saved: %s (%d bytes)", output_path, len(response.content))
        return output_path
```

### 🔍 Syntax & Concepts Explained

| Code | Explanation |
|------|-------------|
| `"xi-api-key"` | ElevenLabs uses a custom header (not the standard `Authorization: Bearer`). Every API has its own auth convention. |
| `"Accept": "audio/mpeg"` | Tells ElevenLabs we want MP3 audio back (not JSON). The response body will be raw audio bytes. |
| `response.content` | Raw bytes of the response body. For JSON APIs you'd use `response.json()`, but here we're getting binary audio data. |
| `.write_bytes(response.content)` | Writes raw bytes to a file. The `Path` object method — cleaner than `open(f, 'wb')`. |
| `response.text[:300]` | If there's an error, only log the first 300 characters. Error responses can be very long HTML pages. |

> **💡 Concept: REST API Pattern**
> Every API call follows the same pattern:
> 1. Build the URL (where to send)
> 2. Set headers (auth + content type)
> 3. Create payload (what to send)
> 4. Send request + check status
> 5. Process response
> This pattern repeats in `nvidia_llm.py`, `tts.py`, and the frontend's `api.ts`.


---

## 📝 Step 7: Document Manager — `backend/documents/manager.py`

**Goal**: CRUD operations for the AI's "memory" (Markdown files on disk).

### 7a. `_ensure_defaults_exist()`
```python
        defaults = {
            "user_details": "# User Details\n\n_Personal information about the user._\n",
            "tasks":        "# Tasks\n\n_To-do items and tasks the user wants to track._\n",
            "memory":       "# Memory\n\n_Things the assistant should remember._\n",
        }
        for doc_name, template in defaults.items():
            path = self._doc_path(doc_name)
            if not path.exists():
                path.write_text(template, encoding="utf-8")
                logger.info("Created default document: %s", path)
```

### 7b. `read()`
```python
        self._validate_name(name)
        path = self._doc_path(name)
        content = path.read_text(encoding="utf-8")
        logger.debug("Read document '%s' (%d chars).", name, len(content))
        return content
```

### 7c. `write()`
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

### 7d. `read_all()`
```python
        return {name: self.read(name) for name in VALID_DOCUMENTS}
```

### 🔍 Syntax & Concepts Explained

| Code | Explanation |
|------|-------------|
| `Literal["append", "replace"]` | Type hint restricting the `mode` parameter to only these two strings. Editors will warn if you pass anything else. |
| `path.read_text(encoding="utf-8")` | Reads the entire file as a string. `encoding="utf-8"` handles special characters (emojis, accented letters). |
| `path.open("a", encoding="utf-8")` | Opens file in **append** mode (`"a"`). Writing adds to the end without erasing existing content. Compare: `"w"` = overwrite, `"r"` = read. |
| `datetime.now().strftime(...)` | Gets current time and formats it as `"2026-02-26 10:30"`. `%Y`=year, `%m`=month, `%d`=day, `%H`=hour, `%M`=minute. |
| `{name: self.read(name) for name in VALID_DOCUMENTS}` | **Dict comprehension** — creates a dictionary in one line. Same as a for-loop but more Pythonic. |
| `self._validate_name(name)` | Defensive programming — check input before using it. Raises `ValueError` for invalid names. |
| `@staticmethod` | A method that doesn't use `self`. It belongs to the class but doesn't need an instance. Could be a regular function, but grouping it here is cleaner. |
| **Singleton pattern**: `doc_manager = DocumentManager()` | Created once at module level. Every file that imports `doc_manager` gets the same instance. |

> **💡 Concept: Why flat-file storage?**
> For a personal assistant, Markdown files are perfect:
> - Human-readable (open in any text editor)
> - No database setup needed
> - Git-friendly (you can track changes)
> - Simple to implement
> For production at scale, you'd use a database, but this is ideal for learning.


---

## 📝 Step 8: RAG Module — `backend/documents/rag.py`

**Goal**: Load all documents and format them as context for the AI prompt.

```python
    all_docs = doc_manager.read_all()

    sections: list[str] = []
    for doc_name, content in all_docs.items():
        sections.append(f"=== Document: {doc_name} ===\n{content}\n")

    context = "\n".join(sections)
    logger.debug("Built RAG context from %d documents (%d chars total).",
                  len(all_docs), len(context))
    return context
```

### 🔍 Syntax & Concepts Explained

| Code | Explanation |
|------|-------------|
| `"\n".join(sections)` | Joins a list of strings with newlines between them. `["a", "b", "c"]` → `"a\nb\nc"`. |
| `all_docs.items()` | Returns key-value pairs from the dict: `[("user_details", "..."), ("tasks", "..."), ...]`. |

> **💡 Concept: RAG (Retrieval-Augmented Generation)**
> RAG = give the AI relevant information before asking it to respond.
> Instead of the AI "knowing" everything, we **retrieve** documents and
> **augment** the prompt with them. The AI **generates** a response using that context.
>
> Our RAG is simple (dump everything in). Production RAG uses:
> - **Embeddings** to convert text to vectors
> - **Vector databases** (Pinecone, ChromaDB) to find relevant chunks
> - **Similarity search** to only inject what's relevant
> 
> We skip all that because our documents are small (< 1000 words total).


---

## 📝 Step 9: Tool Base — `backend/tools/base.py`

**Goal**: Create the framework for adding tools the AI can use.

### 9a. `to_openai_schema()`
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

### 9b. `register_tool()`
```python
    _TOOL_REGISTRY[tool.name] = tool
    logger.info("Registered tool: '%s'", tool.name)
```

### 🔍 Syntax & Concepts Explained

| Code | Explanation |
|------|-------------|
| `ABC` (Abstract Base Class) | A class that **cannot be instantiated** directly. You must create a subclass that implements all `@abstractmethod`s. |
| `@abstractmethod` | Marks a method that subclasses MUST override. If they don't, Python raises `TypeError` at instantiation. |
| `**kwargs: Any` | Accepts any keyword arguments. `kwargs` is a dict. Calling `tool.execute(name="John", age=25)` → `kwargs = {"name": "John", "age": 25}`. |
| `_TOOL_REGISTRY: dict[str, BaseTool] = {}` | Module-level dict acting as a simple registry. The `_` prefix means "private" (convention, not enforced). |
| **Registry pattern** | Tools register themselves when imported. The agent asks "what tools exist?" and gets the schemas. No hardcoding! |

> **💡 Concept: Function Calling / Tool Use**
> Modern LLMs can decide to "call a function" instead of just replying.
> We tell the AI: "Here are tools you can use" (the schemas).
> The AI responds with: "I want to call `write_to_document` with these arguments."
> We execute the tool and give the result back to the AI. Then it replies normally.


---

## 📝 Step 10: Write Document Tool — `backend/tools/write_document.py`

**Goal**: The actual tool that lets the AI save information.

```python
        document_name: str = kwargs["document_name"]
        content: str = kwargs["content"]
        mode: str = kwargs.get("mode", "append")

        logger.info("Tool 'write_to_document' invoked: doc='%s', mode='%s', "
                     "content_length=%d", document_name, mode, len(content))

        result = doc_manager.write(name=document_name, content=content, mode=mode)
        return result
```

### 🔍 Syntax & Concepts Explained

| Code | Explanation |
|------|-------------|
| `kwargs["document_name"]` | Gets the value (crashes if missing — that's fine, it's required). |
| `kwargs.get("mode", "append")` | Gets the value with a default. If the AI doesn't specify mode, we default to "append". |
| **Auto-registration** at bottom | `register_tool(_write_doc_tool)` runs when the file is imported. That's why `graph.py` has `import tools.write_document  # noqa: F401` — just importing it registers the tool! |
| `# noqa: F401` | Tells the linter "I know this import looks unused, but it has a side effect (registration)". |


---

## 📝 Step 11: Agent Prompts — `backend/agent/prompts.py`

```python
    return {
        "role": "system",
        "content": SYSTEM_PROMPT.format(context=context),
    }
```

### 🔍 Explanation

| Code | Explanation |
|------|-------------|
| `SYSTEM_PROMPT.format(context=context)` | Replaces `{context}` in the prompt string with the actual document contents. This is Python's string `.format()` method. |
| `"role": "system"` | The system message is invisible to the user but shapes the AI's behavior. It's like giving the AI its "personality" and "rules". |

> **💡 Concept: Prompt Engineering**
> The system prompt is the most important part of an AI app.
> It defines: personality, capabilities, when to use tools, response style.
> Notice how specific our prompt is — "1-3 sentences", "confirm when saving", etc.


---

## 📝 Step 12: Agent Graph — Nodes — `backend/agent/graph.py`

**Goal**: Build the "brain" of the agent — the processing pipeline.

### 12a. `retrieve_context()`
```python
    logger.info("Node: retrieve_context")
    context = build_context_prompt()
    return {**state, "documents_context": context}
```

### 12b. `invoke_llm()` (the big one!)
```python
    logger.info("Node: invoke_llm")

    system_msg = build_system_message(state.get("documents_context", ""))
    messages: list[dict[str, Any]] = [system_msg]
    messages.extend(state.get("messages", []))

    user_input = state.get("user_input", "")
    if user_input:
        messages.append({"role": "user", "content": user_input})

    for tool_result in state.get("tool_results", []):
        messages.append(tool_result)

    tool_schemas = get_all_tool_schemas()
    response = llm_service.chat(messages=messages, tools=tool_schemas or None)

    tool_calls = response.get("tool_calls", [])
    content = response.get("content", "") or ""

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
        "tool_results": [],
        "agent_response": content,
        "user_input": "",
    }
```

### 12c. `execute_tools()`
```python
    logger.info("Node: execute_tools")

    tool_calls = state.get("tool_calls", [])
    tool_results: list[dict[str, Any]] = []

    for tc in tool_calls:
        func = tc.get("function", {})
        tool_name = func.get("name", "")
        tool_id = tc.get("id", "")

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
        else:
            try:
                result = tool.execute(**args)
            except Exception as exc:
                result = f"Error executing tool '{tool_name}': {exc}"

        tool_results.append({
            "role": "tool", "tool_call_id": tool_id,
            "name": tool_name, "content": result,
        })

    return {**state, "tool_calls": [], "tool_results": tool_results}
```

### 🔍 Syntax & Concepts Explained

| Code | Explanation |
|------|-------------|
| `{**state, "key": value}` | **Dict unpacking** — creates a new dict with all of `state`'s keys, then overrides/adds specific keys. This is how LangGraph nodes return updated state without mutating the original. |
| `state.get("messages", [])` | Safely gets a key with a default (empty list). Prevents `KeyError` if the key doesn't exist. |
| `messages.extend(...)` | Adds all items from another list to this one. Unlike `.append()` which adds the list itself as one item. |
| `tool_schemas or None` | If `tool_schemas` is an empty list (falsy), use `None` instead. Some APIs behave differently with `tools=[]` vs `tools=None`. |
| `**({"tool_calls": ...} if ... else {})` | **Conditional dict unpacking**. If there are tool_calls, add them to the dict. If not, unpack an empty dict (adds nothing). |
| `json.loads(raw_args)` | Parses a JSON string into a Python dict. The LLM sometimes returns arguments as a JSON string `'{"name": "John"}'` instead of a dict. |
| `isinstance(raw_args, str)` | Type check — is this value a string? We handle both cases (str or dict) for robustness. |
| `tool.execute(**args)` | `**` unpacks a dict into keyword arguments. `{"name": "John"}` → `execute(name="John")`. |
| `try/except Exception as exc` | Catches any error during tool execution. We don't want one broken tool to crash the whole agent. |

> **💡 Concept: LangGraph State Machine**
> LangGraph models the agent as a **graph** where:
> - **Nodes** are processing steps (functions)
> - **Edges** connect them in order
> - **State** flows through every node (like a baton in a relay race)
> Each node receives the state, does work, and returns an updated state.


---

## 📝 Step 13: Agent Graph — Routing & Assembly

### 13a. `should_execute_tools()`
```python
    if state.get("tool_calls"):
        return "execute_tools"
    return "generate_response"
```

### 13b. `build_agent_graph()`
```python
    graph = StateGraph(AgentState)

    graph.add_node("retrieve_context", retrieve_context)
    graph.add_node("invoke_llm", invoke_llm)
    graph.add_node("execute_tools", execute_tools)
    graph.add_node("generate_response", generate_response)

    graph.set_entry_point("retrieve_context")
    graph.add_edge("retrieve_context", "invoke_llm")

    graph.add_conditional_edges(
        "invoke_llm", should_execute_tools,
        {"execute_tools": "execute_tools", "generate_response": "generate_response"},
    )
    graph.add_edge("execute_tools", "invoke_llm")   # loop back
    graph.add_edge("generate_response", END)

    compiled = graph.compile()
    logger.info("Agent graph compiled successfully.")
    return compiled
```

### 🔍 Syntax & Concepts Explained

| Code | Explanation |
|------|-------------|
| `StateGraph(AgentState)` | Creates a new graph where the state must match our `AgentState` TypedDict schema. |
| `set_entry_point(...)` | Which node runs first when you call `graph.invoke()`. |
| `add_edge("A", "B")` | After node A finishes, always go to node B. |
| `add_conditional_edges(...)` | After this node, call the routing function to decide where to go next. The dict maps return values to node names. |
| `graph.compile()` | Finalizes the graph. After compilation, you can call `.invoke()` on it. |
| `agent_graph = build_agent_graph()` | Creates the graph once at module import time. Every request reuses the same compiled graph. |

> **💡 The Flow Visualized:**
> ```
> retrieve_context → invoke_llm → [tool_calls?]
>                                     ├─ YES → execute_tools → invoke_llm (loop!)
>                                     └─ NO  → generate_response → END
> ```
> The loop is key! The AI might call multiple tools before giving a final answer.


---

## 📝 Step 14: Flask App — `backend/app.py`

**Goal**: Wire everything together into a REST API.

### 14a. CORS
```python
    CORS(app, resources={r"/api/*": {"origins": "*"}})
```

### 14b. `chat()` — The full pipeline
```python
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
```

### 14c. `serve_audio()`
```python
        filepath = config.TEMP_AUDIO_DIR / filename
        if not filepath.exists():
            return jsonify({"error": "Audio file not found."}), 404
        mimetype = "audio/mpeg" if filepath.suffix == ".mp3" else "audio/wav"
        return send_file(str(filepath), mimetype=mimetype)
```

### 🔍 Syntax & Concepts Explained

| Code | Explanation |
|------|-------------|
| `CORS(app, resources={...})` | **Cross-Origin Resource Sharing** — allows the frontend (localhost:3000) to make requests to the backend (localhost:5000). Without this, the browser blocks the request. |
| `@app.route("/api/chat", methods=["POST"])` | **Decorator** — registers this function as the handler for `POST /api/chat`. Flask calls it when a request arrives at that URL. |
| `request.files["audio"]` | Flask's way to access uploaded files from a `multipart/form-data` request. |
| `return jsonify({...}), 400` | Returns a JSON response with HTTP status 400 (Bad Request). The tuple `(response, status_code)` is a Flask convention. |
| `try/except/finally` | `try` = attempt this code. `except` = handle errors. `finally` = ALWAYS run this (cleanup), even if an error occurred. |
| `wav_path.unlink(missing_ok=True)` | Deletes the temp file. `missing_ok=True` means don't crash if the file was already deleted. |
| `conversation_history.copy()` | Pass a copy so the agent doesn't modify our list while processing. |
| `conversation_history.clear(); .extend(...)` | Replace the history with the updated version from the agent. |
| `send_file(str(filepath), mimetype=...)` | Flask's way to serve a file for download/streaming. `mimetype` tells the browser what type of file it is. |
| `app.run(host="0.0.0.0", ...)` | `0.0.0.0` means "listen on all network interfaces" (not just localhost). `debug=True` enables auto-reload on code changes. |

> **💡 Concept: The Full Pipeline**
> ```
> User clicks orb → Browser records WebM audio
>   → Frontend sends audio to POST /api/chat
>     → Backend converts WebM → WAV
>     → Whisper transcribes WAV → text
>     → LangGraph agent processes text (with RAG + tools)
>     → ElevenLabs converts response → MP3 audio
>   ← Backend returns {transcript, response_text, audio_url}
> ← Frontend plays audio + shows text
> ```


---

## 🚀 Step 15: Run It!

```bash
# Terminal 1: Backend
cd backend
venv\Scripts\activate
python app.py

# Terminal 2: Frontend
cd frontend
npm run dev
```

Open http://localhost:3000 → Click the orb → Speak → Watch the magic! ✨


---

## 📂 Quick Reference Checklist

| # | File | Lines to Add | Key Concept |
|---|------|-------------|-------------|
| 1 | `config.py` | ~15 | Environment variables, Path objects |
| 2 | `utils/logger.py` | ~8 | Python logging, handlers |
| 3 | `utils/audio.py` | ~15 | Audio conversion, BytesIO, UUID |
| 4 | `services/nvidia_llm.py` | ~35 | REST API calls, HTTP headers |
| 5 | `services/stt.py` | ~12 | Whisper, lazy loading pattern |
| 6 | `services/tts.py` | ~25 | ElevenLabs API, binary responses |
| 7 | `documents/manager.py` | ~25 | File I/O, append mode, timestamps |
| 8 | `documents/rag.py` | ~10 | RAG concept, context injection |
| 9 | `tools/base.py` | ~10 | ABC, registry pattern, OpenAI schema |
| 10 | `tools/write_document.py` | ~8 | kwargs, tool execution |
| 11 | `agent/prompts.py` | ~4 | System prompts, string formatting |
| 12 | `agent/graph.py` (nodes) | ~60 | LangGraph nodes, state management |
| 13 | `agent/graph.py` (graph) | ~20 | Graph assembly, conditional edges |
| 14 | `app.py` | ~50 | Flask routes, full pipeline |

**Total: ~300 lines of code → fully working AI voice assistant!** 🎉
