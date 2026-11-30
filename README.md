# AI Story Creator

A **terminal-based Gen Z story generator** that writes chaotic school scenes **one line at a time**, now powered by **[xAI Grok](https://x.ai/api)**.

This project matches the **[v1.2.1 release](https://github.com/MicahThePro/GPT-Story-Creator/releases/tag/v1.2.1)** (`story-creator.py` + `important.dbconfig`). The zip on the Releases tab also includes **Windows ffmpeg** for TTS; that folder is optional on Linux/macOS if your system can play MP3s.

---

## What you need

- **Python 3.10+**
- **`story-creator.py`** and **`important.dbconfig`** (both in this repo root)
- An **xAI API key** from [console.x.ai](https://console.x.ai/)

---

## Quick start

```bash
git clone https://github.com/MicahThePro/GPT-Story-Creator.git
cd GPT-Story-Creator

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

pip install -r requirements.txt

# Option A: environment variable (recommended)
export XAI_API_KEY='your_key_here'

# Option B: the script will prompt once and save to ~/.xai_key

python story-creator.py
```

**Do not double-click the `.py` file** — run it from a terminal (CMD, PowerShell, or bash) as in the release notes.

---

## Environment variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `XAI_API_KEY` | — | Your xAI key (preferred over saved file) |
| `XAI_MODEL` | `grok-4.7` | Model id ([xAI docs](https://docs.x.ai/docs/models)) |
| `XAI_BASE_URL` | `https://api.x.ai/v1` | OpenAI-compatible API base |
| `STORY_CREATOR_SKIP_BOOTSTRAP` | unset | Set to `1` for tests (skips pygame/TTS install) |

**Why `grok-4.7`?** xAI’s public API lists **`grok-4.7`** as the current flagship text model. Override with `XAI_MODEL` if you prefer another supported id.

Older releases saved **`~/.openai_key`** for ChatGPT. This version uses **`~/.xai_key`** and **`XAI_API_KEY`**. Type **`reset-key`** in the app to clear saved keys.

---

## Commands (in the story loop)

| Command | Action |
|---------|--------|
| `n` / `next` | Next story line |
| `stop` | Start wrap-up (3 final lines) |
| `exit` | Leave without saving wrap-up |
| `tts` | Toggle Edge TTS voices |
| `auto` | Auto-advance every 3 seconds |
| `say Name: line` | Add your own line |
| `help` | Full command list |

---

## Optional: TTS + ffmpeg

Release **v1.2.1** ships a large **`ffmpeg/`** folder for Windows. It is **not** stored in this git repo (size). To match the release bundle:

1. Download [story-creator.zip from v1.2.1](https://github.com/MicahThePro/GPT-Story-Creator/releases/download/v1.2.1/story-creator.zip)
2. Copy the `ffmpeg` folder next to `story-creator.py`

---

## Tests (no API key)

```bash
pip install -r requirements-dev.txt
STORY_CREATOR_SKIP_BOOTSTRAP=1 pytest -q
```

---

## `important.dbconfig`

Required at runtime. It is public base64 story flavor text (included in releases since v1.0.0). **Not** an API secret.

---

## Migrating from OpenAI (v1.2.1 release)

| Before (release) | After (this branch) |
|------------------|---------------------|
| `~/.openai_key` | `~/.xai_key` or `XAI_API_KEY` |
| `gpt-4o-mini` | `grok-4.7` (env override) |
| `api.openai.com` | `https://api.x.ai/v1` |

Story tone, colors, TTS, item assignment, and commands are unchanged from **v1.2.1**.