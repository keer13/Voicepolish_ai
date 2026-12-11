# VoicePolish AI — Project Documentation

**VoicePolish AI** is an AI-powered speech and text improvement web application. Users can create an account, log in, record or upload voice notes (or type text directly), polish grammar and style using Google Gemini, compare the original and improved text side by side, listen to or download natural-sounding speech, and browse their personal correction history.

---

## 1. Tools & Technologies Used

| Layer | Tool / Library | Purpose in VoicePolish AI |
| :--- | :--- | :--- |
| **Language & Environment** | **Python 3.11** (Conda env `voicepolish`) | Isolated runtime compatible with PyTorch and audio/ML libraries on Apple Silicon (`arm64`) |
| **Web Interface (UI)** | **Streamlit** (`streamlit>=1.39.0`) | Builds the Login/Sign Up page, input tabs, microphone recorder (`st.audio_input`), file uploader, side-by-side columns, audio player, and sidebar without writing HTML/JS frontends |
| **Speech-to-Text (STT)** | **OpenAI Whisper** (`openai-whisper`) + **PyTorch** | Runs locally on your Mac (offline after first `base` model download) to transcribe `.wav`, `.mp3`, `.m4a`, `.webm`, and `.ogg` audio into text |
| **Audio Decoding** | **FFmpeg** (`ffmpeg 7.1` via `conda-forge`) | Required by Whisper behind the scenes to decode recorded and uploaded audio formats |
| **Text Correction & Style** | **Google Gemini API** (`google-genai`, model `gemini-2.5-flash`) | Fixes grammar, spelling, sentence flow, and vocabulary while preserving original meaning in 4 writing styles |
| **Text-to-Speech (TTS)** | **Edge TTS** (`edge-tts`) | Converts corrected text into natural-sounding MP3 speech in memory (free, no paid TTS subscription) |
| **Database** | **SQLite** (Python built-in `sqlite3`) | Stores user accounts and per-user correction history locally in `data/history.db` |
| **Password Security** | Python `hashlib` + `hmac` + `os.urandom` | Hashes passwords using **PBKDF2-HMAC-SHA256** (`260,000` iterations + 16-byte random salt per user) and verifies them in constant time |
| **Secrets Management** | **python-dotenv** | Loads `GEMINI_API_KEY` safely from `.env` so API keys are never hardcoded in source files |

---

## 2. Project Structure

```text
voicePolish_ai/
├── app.py                   # Main Streamlit app (Auth UI + Dashboard UI)
├── config.py                # Central settings (loads .env, model names, DB path, styles)
├── requirements.txt         # Python dependencies
├── .env                     # Private Gemini API key (created locally, ignored by Git)
├── .env.example             # Template showing required environment variables
├── .gitignore               # Excludes .env, data/, *.db, __pycache__/, temp audio
├── README.md                # Project documentation and setup guide
│
├── services/                # Core business & AI logic (separated from UI)
│   ├── __init__.py
│   ├── auth_service.py      # Validation, PBKDF2 hashing, register_user(), authenticate_user()
│   ├── stt_service.py       # Local Whisper transcription (transcribe_audio())
│   ├── llm_service.py       # Gemini prompt building & text polishing (polish_text())
│   └── tts_service.py       # edge-tts MP3 generation in memory (text_to_speech())
│
├── database/                # Data persistence layer
│   ├── __init__.py
│   └── db.py                # SQLite tables, user CRUD, and user-scoped history queries
│
├── utils/                   # Helper utilities
│   ├── __init__.py
│   └── audio_helpers.py     # Temporary audio file creation and cleanup
│
└── data/
    └── history.db           # Auto-created local SQLite database
```

---

## 3. How Everything Works (Step-by-Step)

### A. Startup & Routing (`app.py`)
1. `main()` runs `st.set_page_config(...)`, initializes SQLite tables via `init_db()`, applies CSS styling via `_inject_styles()`, and checks `st.session_state["user"]`.
2. If no user is signed in (`user is None`), `_render_auth_page()` renders the **Sign In** and **Create Account** tabs.
3. Once signed in, `_render_dashboard(user)` renders the full VoicePolish AI workspace.

### B. Authentication & Security (`services/auth_service.py` + `database/db.py`)
1. **Sign Up (`register_user`)**:
   - Checks that the full name has at least 2 characters, email matches a valid format (normalized to lowercase), password and confirmation match, and password is at least 8 characters with both letters and numbers.
   - Verifies the email is not already registered in SQLite.
   - Generates a random 16-byte salt and hashes the password with PBKDF2-HMAC-SHA256 (`260,000` iterations) via `hash_password()`.
   - Stores `full_name`, `email`, `password_hash`, and `created_at` in the `users` table (`create_user()`).
2. **Sign In (`authenticate_user`)**:
   - Looks up the user by normalized email (`get_user_by_email()`).
   - Verifies the password in constant time (`hmac.compare_digest` inside `verify_password()`).
   - Stores only safe public fields (`id`, `full_name`, `email`, `created_at`) in `st.session_state["user"]`.
3. **Log Out (`_logout`)**:
   - Clears `user`, `result`, and `auth_notice` from `st.session_state` and reruns the app back to the login screen.

### C. Voice Input Flow (`_render_voice_tab` → `stt_service.py` → `audio_helpers.py`)
1. The user either records with the microphone (`st.audio_input`) or uploads an audio file (`st.file_uploader` supporting `.wav`, `.mp3`, `.m4a`, `.webm`, `.ogg`).
2. Clicking **Transcribe & Polish** writes the audio bytes to a temporary file (`save_temp_audio()`), because Whisper + `ffmpeg` read from a file path.
3. `_load_model()` loads the Whisper `base` model once and caches it in memory with `@lru_cache(maxsize=1)`.
4. `transcribe_audio()` runs `model.transcribe(..., fp16=False)` to produce raw text, and `cleanup_temp_file()` always removes the temporary file in a `finally:` block.
5. The transcribed text then enters the shared `_process_and_store()` pipeline.

### D. Text Input & Polishing Flow (`_render_text_tab` → `llm_service.py`)
1. Or, on the **Text Input** tab, the user types/pastes text directly and clicks **Polish Text**.
2. `_process_and_store()` calls `polish_text(original_text, style=style)` in `services/llm_service.py`:
   - Reads `GEMINI_API_KEY` from `.env` (via `config.py`).
   - Uses `STYLE_INSTRUCTIONS` to apply rules for **Professional**, **Formal**, **Casual**, or **Simple English**.
   - Calls `genai.Client(...).models.generate_content(...)` on `gemini-2.5-flash` (`temperature=0.3`) instructing Gemini to preserve exact meaning and return only the corrected text.

### E. Speech Synthesis, Comparison & History (`tts_service.py` + `db.py`)
1. `_process_and_store()` passes the polished text to `text_to_speech(corrected_text, voice=voice_id)` in `services/tts_service.py`, which streams `edge-tts` MP3 audio chunks into memory (`bytes`) without creating temp files.
2. `save_history(...)` saves the entry in SQLite linked to the logged-in user's `user_id`.
3. `_render_sidebar_history(user)` fetches up to 15 recent entries for that user (`get_history(limit=15, user_id=user["id"])`) so new entries appear immediately in the sidebar, with a **Clear History** button (`clear_history(user_id=user["id"])`).
4. `_render_results()` displays **Original Text** and **Corrected Text** side by side (`st.columns(2)`), plays the MP3 audio (`st.audio`), and provides **Download Audio (.mp3)** (`st.download_button`).

---

## 4. SQLite Database Schema (`data/history.db`)

- **`users`**: `id` (PK), `full_name`, `email` (`UNIQUE`), `password_hash`, `created_at`
- **`history`**: `id` (PK), `user_id` (FK → `users.id`), `created_at`, `input_type` (`"audio"` or `"text"`), `style`, `original_text`, `corrected_text`

---

## 5. Setup & Running

1. Create `.env` from `.env.example` and add your free Google AI Studio key:
   ```bash
   cp .env.example .env
   ```
   Set inside `.env`:
   ```env
   GEMINI_API_KEY=your_actual_key_here
   ```

2. Activate the Conda environment and launch Streamlit:
   ```bash
   cd /Users/keerthana/Documents/voicePolish_ai
   conda activate voicepolish
   streamlit run app.py
   ```
