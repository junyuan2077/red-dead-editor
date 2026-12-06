# 🤠 Red Dead Editor — English Writing Practice (Est. 1899)

Red Dead Editor is a single-page web application (SPA) paired with a FastAPI backend designed to help you practice and improve your English writing. Styled in an immersive **rugged Western theme** reminiscent of *Red Dead Redemption* (circa 1899), it uses Google Gemini to evaluate, rewrite, hone, and narrate your journal entries.

---

## 🌟 Key Features

1. **Evaluate (Assessment & Underlines)**
   - Analyzes your writing for **Grammar**, **Spelling**, **Style**, and **Vocabulary** issues using Google Gemini.
   - Highlights issues with color-coded underlines, syncs active sidebar cards as you move the caret, and numbers each issue card out of the total evaluated issues (`N / total`).
   - Supports one-click **Apply Fix**, **Apply All**, and **Dismiss** controls with individual undo support, plus a **Revert Fix** / **Revert All** button in the Corrections & Suggestions panel once all issues are resolved to undo all applied fixes at once.

2. **Rewrite (Interleaved Comparison, Shadowing & Memory Recall)**
   - Provides sentence-by-sentence rewrites with explanations of each improvement.
   - Displays an interleaved original vs. rewritten comparison view while keeping your underlying draft intact.
   - Each rewritten sentence includes inline **Listen (Speaker)** and **Repeat (Shadowing)** controls, and double-clicking any rewritten sentence copies it to the clipboard.
   - Includes **Recall Mode** (toggle via the **Recall** button or `R` shortcut) to practice writing rewritten sentences from memory line by line (`Enter` to grade, press `Enter` twice on an empty line to reveal), with word-level diff grading and a live accuracy/mistake tally in the sidebar.

3. **Hone (Narrative Polish & Commentary)**
   - Transforms your passage into vivid, cohesive prose while preserving paragraph structure and chronological order.
   - Lists key stylistic upgrades (`improvements`) in the sidebar explaining how imagery, word choice, and rhythm were elevated.
   - Includes mode-aware **Copy Text** and read-only view indicators.

4. **Text-to-Speech & Repeat Shadowing (Gemini TTS, Waveform Comparison & A-B Looping)**
   - Synthesizes expressive old-world narration via **Gemini 3.8 Flash TTS** (`Leda` voice) with style steering.
   - Includes an inline **waveform scrubber**, playback speed selector (`0.5x`–`1.5x`), and **keyboard shadowing shortcuts** displayed in the footer (`P`/`N` previous/next sentence paused, `Space` play/pause or stop recording, `0` replay from start, `V` record/re-record or stop, `A`/`B` set loop bounds, `X` clear loop, `R` toggle Recall mode).
   - **Repeat Shadowing Recorder**: Enabled once a sentence's original TTS waveform is loaded. Records in silence with wired-earbud-friendly mic settings (`noiseSuppression` on, aggressive `echoCancellation`/`autoGainControl` off), streams live voice bars over the dimmed original waveform, and auto-stops at `max(4s, 1.3× original + 1.5s)` (or earlier on click).
   - **Layered Waveform Comparison**: Clicking Repeat plays back your take in chalk-ivory layered over the dimmed gold original on a shared real-time axis (with scrubbing, speed, and A-B looping on both tracks). Once a take exists, click the **Re-record** mic button beside `1.0x` (or press `V`) to record a fresh take; leading/excess trailing silence is auto-trimmed and each sentence stores 0 or 1 take as universal 16 kHz WAV synced per user in SQLite (`user_recordings`) plus browser IndexedDB.
   - Caches generated TTS audio across three tiers: browser IndexedDB (`rdo_audio_cache`), server in-memory LRU (`TTS_CACHE_MAX_ITEMS`), and persistent global SQLite storage (`tts_cache` in `data/rde.sqlite3`) so any sentence only hits the Gemini TTS API once.

5. **Invite-Only Accounts & Cloud Persistence**
   - Supports invite-only username login backed by `HttpOnly` session cookies and SQLite cloud storage (`storage.py`).
   - Preserves journal entries, titles, and Evaluate/Rewrite/Hone states across devices, with local browser storage support.
   - Includes `manage_users.py` CLI to provision, list, remove accounts, and revoke active sessions.

---

## 🛠️ Architecture & Tech Stack

- **Frontend**: Single-page application built with Semantic HTML5, CSS Variables (responsive layout, dark/light themes, custom Western typography), and vanilla JavaScript.
- **Backend**: FastAPI server with per-IP rate limiting, GZip compression, session auth, and SQLite persistence.
- **AI Models (Google GenAI SDK)**:
  - **Text Analysis (`Evaluate` / `Rewrite` / `Hone`)**: `gemini-4-hydrogen` (default, `LOW` thinking level).
  - **Text-to-Speech (`TTS`)**: `gemini-3.8-flash-tts` (default voice `Leda`).

---

## 🚀 Setup & Run Instructions

### Prerequisites
- Python 3.10+
- A Google Gemini API key

### 1. Environment Setup
Clone the repository and create your virtual environment:

```bash
git clone https://github.com/junyuan2077/red-dead-editor.git
cd red-dead-editor

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Create a `.env` file from the example:

```bash
cp .env.example .env
```

Edit `.env` to include your Gemini API key:

```env
GEMINI_API_KEY=your-actual-gemini-api-key
```

### 3. Manage Invite-Only Users (Optional)
Use `manage_users.py` to manage provisioned usernames:

```bash
python manage_users.py add <username>
python manage_users.py list
python manage_users.py revoke-sessions <username>
python manage_users.py remove <username>
```

### 4. Launching the Application
Start the server with:

```bash
python launch.py
```

Or run FastAPI directly with Uvicorn:

```bash
uvicorn main:app --host 127.0.0.1 --port 8000
```

Open your browser and navigate to `http://127.0.0.1:8000` to start writing.

---

## 📁 Directory Structure

```
├── frontend/             # Single Page Application frontend
│   ├── assets/           # Custom fonts (.woff2/.woff) & WebP/PNG assets
│   ├── index.html        # Main app entry structure
│   ├── style.css         # Immersive Western stylesheets
│   └── app.js            # Core UI state, editor, Recall grading, waveform & audio cache
├── scripts/              # Asset optimization & helper scripts
├── tests/                # Unit tests (TTS & user recording SQLite persistence)
├── main.py               # FastAPI server, auth, rate limiting & API routes
├── gemini_bridge.py      # Google Gemini API connector (Evaluate/Rewrite/Hone/TTS)
├── storage.py            # SQLite persistence for users, sessions, entries, TTS & recordings
├── manage_users.py       # CLI for managing invite-only user accounts
├── launch.py             # Launcher script for the application
├── requirements.txt      # Python dependencies
├── .env.example          # Example environment configuration
└── README.md             # You are here!
```

---

## 🤝 Contributing
Contributions, bug reports, and theme suggestions are welcome. Grab your saddle and feel free to open a Pull Request!
