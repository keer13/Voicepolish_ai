# 🎙️ VoicePolish AI
### AI-Powered Speech & Text Improvement Application

VoicePolish AI is an AI-powered web application that helps users improve their written and spoken communication. It converts voice recordings into text, corrects grammar and sentence structure, and generates natural-sounding speech from the improved text.

public url: https://keer13-voicepolish-ai-app-h9idto.streamlit.app

## ✨ Features

- **Speech-to-Text Conversion:** Converts voice recordings into text using OpenAI Whisper.
- **AI-Powered Text Correction:** Improves grammar, spelling, vocabulary, and sentence structure using Google Gemini.
- **Multiple Writing Styles:** Supports Professional, Formal, Casual, and Simple English.
- **Text-to-Speech:** Converts corrected text into natural-sounding audio using Edge TTS.
- **Audio Download:** Allows users to download generated speech as MP3 files.
- **User Authentication:** Supports account registration and login with password hashing.
- **Correction History:** Saves original and corrected text for users to access later.
- **Voice and Text Input:** Allows users to provide input through audio recordings, uploaded audio files, or typed text.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Streamlit | Web application interface |
| OpenAI Whisper | Speech recognition |
| Google Gemini API | AI-powered text correction |
| Edge TTS | Text-to-speech generation |
| Supabase PostgreSQL | Database management |
| psycopg2 | PostgreSQL connectivity |
| SQLite | Earlier local database implementation |

## 📂 Project Structure

```text
VoicePolish-AI/
│
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── .env.example
│
├── database/
│   ├── __init__.py
│   └── db.py
│
├── services/
│   ├── __init__.py
│   ├── auth_service.py
│   ├── llm_service.py
│   ├── stt_service.py
│   └── tts_service.py
│
└── utils/
    ├── __init__.py
    └── audio_helpers.py
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/keer13/Voicepolish_ai.git
cd Voicepolish_ai
```

### 2. Create a Conda Environment

```bash
conda create -n voicepolish python=3.11
conda activate voicepolish
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

Whisper also requires FFmpeg. Install it if it is not already available in your environment.

For Conda:

```bash
conda install -c conda-forge ffmpeg
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory.

Add your credentials:

```env
GEMINI_API_KEY=your_gemini_api_key
DATABASE_URL=your_supabase_postgresql_connection_string
```

Replace the placeholders with your own credentials.

### 5. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🗄️ Database

VoicePolish AI uses Supabase PostgreSQL to store:

- User account details
- Password hashes
- Correction history
- Original and corrected text
- Writing styles and input types

Database tables are initialized when the application starts.

## 🔐 Security

- Passwords are hashed before storage.
- API keys and database credentials are stored in environment variables or deployment secrets.
- Sensitive configuration files are excluded from version control using `.gitignore`.

**Never upload your `.env` file or expose your database credentials in a public repository.**

## 🚀 Deployment

The application is designed for deployment using Streamlit Community Cloud with Supabase PostgreSQL as its database.

Deployment secrets must be configured through Streamlit Cloud's app settings.

## 👩‍💻 Author

**Keerthana G.**

Artificial Intelligence and Machine Learning Engineering Student

---

*VoicePolish AI – Making communication clearer, one sentence at a time.*
