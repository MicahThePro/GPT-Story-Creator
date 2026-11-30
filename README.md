# AI Story Creator

A **terminal-based Gen Z story generator** that writes chaotic school scenes **one line at a time**, powered by **[xAI Grok](https://x.ai/api)**.

You pick a class subject and a story topic, optionally assign items to characters, then Grok adds dialogue from fictional students and teachers until you stop or the scene wraps.

> **Note:** Older versions of this repo described ChatGPT / OpenAI. The app now uses the xAI API (`XAI_API_KEY`) with model **`grok-4.7`** by default.

---

## What you need

- **Python 3.10+**
- An **xAI API key** (free tier / billing is managed in the xAI console)

---

## Get an xAI API key

1. Go to **[https://console.x.ai/](https://console.x.ai/)** and sign in.
2. Open **API keys** and create a new key.
3. Copy the key — you will **not** see it again. Never commit it to Git.

---

## Setup (beginner-friendly)

```bash
# 1. Clone the repo
git clone https://github.com/MicahThePro/GPT-Story-Creator.git
cd GPT-Story-Creator

# 2. Create a virtual environment (recommended)
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
# Optional: dev tools for tests
pip install -r requirements-dev.txt

# 4. Configure your API key
cp .env.example .env
# Edit .env and set XAI_API_KEY=...
# Or export in the terminal:
export XAI_API_KEY='your_key_here'
```

### Optional environment variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `XAI_API_KEY` | *(required)* | Your xAI API key |
| `XAI_MODEL` | `grok-4.7` | Model id (see [xAI models docs](https://docs.x.ai/docs/models)) |
| `XAI_BASE_URL` | `https://api.x.ai/v1` | OpenAI-compatible base URL |
| `STORY_CREATOR_MOCK` | unset | Set to `1` to run **without** calling the API (for testing) |

**Why `grok-4.7`?** As of late 2025, xAI documents **`grok-4.7`** as the current flagship text model on the public API (500k context, chat completions). You can override with `XAI_MODEL` if you prefer another supported id (e.g. `grok-4.6`).

---

## Run the app

```bash
python -m story_creator
```

Or after `pip install -e .`:

```bash
story-creator
```

### Controls & behavior

- **Empty input** where text is required → the app asks again instead of crashing.
- **Ctrl+C** → clean exit message (exit code 130).
- **Missing `XAI_API_KEY`** → friendly instructions on stderr; exit code **1**.
- **API / network errors** → message explaining what went wrong; your story so far is kept.

---

## Run tests (no API key needed)

```bash
STORY_CREATOR_MOCK=1 pytest -q
```

Tests also cover the “missing API key” path without calling xAI.

---

## Project layout

```
story_creator/
  __main__.py      # python -m story_creator
  cli.py           # prompts, story loop, Ctrl+C handling
  client.py        # xAI Grok client (OpenAI SDK + base_url)
  config.py        # env vars & defaults
  prompts.py       # Gen-Z tone & scene context
tests/
requirements.txt
.env.example
```

---

## Voice acting

The README used to mention optional AI voice acting. That is **not implemented** in this CLI yet — only text lines are generated. You can add TTS later as a separate feature.

---

## License

Add a license file if you plan to share this publicly.