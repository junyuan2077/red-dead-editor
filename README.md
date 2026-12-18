# 🤠 Red Dead Editor

An 1899-Western-themed English writing practice app (vanilla JS SPA + FastAPI + Google Gemini) for evaluating, rewriting, honing, shadowing, and recalling journal entries.

## Features

- **Evaluate** — Flags **Grammar**, **Spelling**, **Style**, and **Vocabulary** issues with color-coded underlines, caret-synced numbered cards (`N / total`), **Apply Fix** / **Apply All** / **Dismiss**, individual undo, and bulk **Revert All**.
- **Rewrite & Recall Mode** — Interleaved sentence-by-sentence rewrites with explanations, inline **Listen** / **Repeat** controls, and double-click to copy. Toggle **Recall Mode** (`R`) to retype sentences from memory (`Enter` to grade, double-`Enter` on an empty line to reveal) with word-level diffing (accepting equivalent contractions/expansions like `they are` ↔ `they're`), sentence undo, and a live accuracy tally.
- **Hone** — Polishes the full passage into cohesive prose while preserving paragraph order, paired with sidebar upgrade notes.
- **TTS & Shadowing** — Narrates rewritten sentences via Gemini TTS (automatically skipping leading list numbers like `1.`, `2.`) with an inline waveform scrubber, speed toggle (`0.75x` / `1.0x`), and A-B looping. Record and compare your own take layered over the original waveform (auto-trimmed 16 kHz WAV synced per user), backed by 3-tier TTS caching (IndexedDB, in-memory LRU, and SQLite).
  - **Shortcuts:** `P`/`N` prev/next sentence · `Space` play/pause or stop recording · `0` replay · `V` record/re-record · `A`/`B` loop bounds · `X` clear loop · `/` toggle speed · `R` Recall mode.
- **Accounts & Sync** — Invite-only username login with `HttpOnly` session cookies and SQLite persistence across devices, managed via `manage_users.py`.

## Stack

- **Frontend:** Vanilla JS, HTML5, CSS Variables (dark/light themes, custom Western fonts)
- **Backend:** FastAPI, SQLite (`storage.py`), GZip, per-IP rate limiting
- **Models (Google GenAI SDK):** `gemini-4-hydrogen` (`LOW` thinking) for Evaluate / Rewrite / Hone · `gemini-3.8-flash-tts` (`Leda` voice) for TTS

## Quick Start

Requires **Python 3.10+** and a **Gemini API key**.

```bash
git clone https://github.com/junyuan2077/red-dead-editor.git
cd red-dead-editor
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Set GEMINI_API_KEY in .env
```

Optional user management:

```bash
python manage_users.py add <username>
python manage_users.py list
python manage_users.py revoke-sessions <username>
python manage_users.py remove <username>
```

Run the server (then open `http://127.0.0.1:8000`):

```bash
python launch.py
# or: uvicorn main:app --host 127.0.0.1 --port 8000
```

## Project Layout

```text
├── frontend/          # SPA (index.html, style.css, app.js, assets/)
├── main.py            # FastAPI routes, auth & rate limiting
├── gemini_bridge.py   # Gemini API integration (Evaluate / Rewrite / Hone / TTS)
├── storage.py         # SQLite persistence (users, sessions, entries, TTS, recordings)
├── manage_users.py    # Invite-only user CLI
├── launch.py          # App launcher
├── scripts/           # Asset optimization helpers
└── tests/             # Unit tests
```

## Contributing

Issues, bug reports, and Pull Requests are welcome.
