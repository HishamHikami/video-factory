# Video Factory — هندسة الأشياء اليومية

Every day at **18:00 Riyadh (15:00 UTC)** a GitHub Actions run makes one finished 25–35 s vertical
video explaining how an everyday object works, in Saudi-dialect Arabic, and sends it to you on
Telegram with a caption and hashtags. You upload it to TikTok by hand.

Cost: GitHub Actions minutes (free tier) + ElevenLabs characters (~350–450 per video) + your Claude
subscription (via `claude setup-token`). No servers, no music libraries.

```
topics.yml ──pick──► Claude writes script.json ──► ElevenLabs voice + word timings
      ▲                                                    │
      │      Claude writes scenes.py, renders stills, looks at them, fixes ◄┘
      │                                                    │
   commit ◄── Telegram sendVideo ◄── mux ◄── SFX ◄── full render (1 file/scene, concat -c copy)
```

## Setup checklist

### 1. Telegram bot
1. In Telegram, open **@BotFather** → `/newbot` → pick a name and a username ending in `bot`.
2. Copy the token it gives you (`123456789:AA...`) → this is `TELEGRAM_BOT_TOKEN`.
3. Open a chat with your new bot and press **Start** (send it any message, e.g. `hi`).

### 2. Your chat ID
1. In a browser open `https://api.telegram.org/bot<TOKEN>/getUpdates` (paste your token).
2. Find `"chat":{"id": 123456789, ...}` in the response → that number is `TELEGRAM_CHAT_ID`.
   (Empty result? Send the bot another message and reload. For a group, add the bot to the
   group, post a message there; group IDs are negative, e.g. `-1001234567890`.)

### 3. Claude token
1. Install Claude Code on your computer: `npm install -g @anthropic-ai/claude-code`.
2. Run `claude setup-token`, log in with your Claude account (Pro/Max).
3. Copy the long-lived token it prints → `CLAUDE_CODE_OAUTH_TOKEN`.
   (Alternative: an Anthropic API key as `ANTHROPIC_API_KEY` — billed per token, so this is the
   option that costs money; the OAuth token is used whenever it is set.)

### 4. ElevenLabs
1. API key: elevenlabs.io → **Developers → API Keys** → create → `ELEVENLABS_API_KEY`.
2. Voice: pick or clone a Saudi/Gulf Arabic voice in **Voices**, open it, **Copy voice ID** → `ELEVENLABS_VOICE_ID`.
   The model is `eleven_multilingual_v2`.

### 5. Add the secrets to GitHub
Repository → **Settings → Secrets and variables → Actions → New repository secret**, one each:

| Secret | Value |
|---|---|
| `CLAUDE_CODE_OAUTH_TOKEN` | from `claude setup-token` |
| `ELEVENLABS_API_KEY` | ElevenLabs API key |
| `ELEVENLABS_VOICE_ID` | ElevenLabs voice ID |
| `TELEGRAM_BOT_TOKEN` | from BotFather |
| `TELEGRAM_CHAT_ID` | from getUpdates |
| `ANTHROPIC_API_KEY` | *(optional fallback)* |

Optional **variable** (same page, *Variables* tab): `CLAUDE_MODEL` to pin the model Claude uses.

### 6. Allow the workflow to push
**Settings → Actions → General → Workflow permissions → Read and write permissions** (it commits
each finished episode folder + `topics.yml`).

### 7. Test it
**Actions → Daily video → Run workflow** (optionally type a topic, e.g. `stapler`). In ~15–30 min
the video arrives on Telegram. The MP4 + a contact sheet of stills are also attached to the run
as an artifact for 7 days. If any step fails you get a short Telegram message with the error and a link.

## How it works

| Stage | Who | Command |
|---|---|---|
| 1. pick next pending topic | script | `python pipeline/run.py pick [--topic X]` |
| 2. write Saudi-dialect script (4–6 beats) | Claude | brief: `pipeline/prompts/script.md` → `check-script` |
| 3. voice + word timings | ElevenLabs | `python pipeline/run.py voice <slug>` (cached by text hash) |
| 4. scene code, one function per beat | Claude | brief: `pipeline/prompts/scenes.md` |
| 5. stills at 30/60/90 % → review → fix | Claude | `python pipeline/run.py stills <slug> [--scene N]` |
| 5b. full render + SFX + mux | script | `python pipeline/run.py render <slug>` |
| 6. Telegram | script | `python pipeline/run.py deliver <slug>` |
| 7. mark done + commit | workflow | `python pipeline/run.py done <slug>` |

Locally, `python pipeline/run.py all [--topic X] [--no-deliver] [--commit]` does everything,
calling the `claude` CLI for the creative steps (needs `ffmpeg`, `libraqm`, `pip install -r requirements.txt`,
and the Alexandria font in `~/fonts/` or `$VF_FONT_DIR`).

Each step writes into `episodes/<slug>/` — if a file already exists (e.g. you hand-edit `script.json`
and re-run the workflow with that topic), that step is skipped, and the voice is only regenerated
when the text changes, so re-runs don't spend ElevenLabs characters.

### Duration control
The voice decides scene lengths (each beat's audio sets its scene). If the voice comes out longer
than 35 s it is sped up for free with `atempo` (max ×1.15) instead of paying for a second TTS call;
if it is still outside 25–35 s the run fails with a message telling you which way to adjust.

### Style rules
See `CLAUDE.md` — they are enforced partly by code (`run.py lint` forbids text drawing and blue colour
literals; `stills` flags off-centre content and blue pixels) and partly by Claude's still review.

### Repo layout
```
engine/      palette.py  iso.py  subtitles.py  sfx.py  render.py
episodes/    <slug>/script.json  voice/  scenes.py   (out/ is git-ignored)
pipeline/    run.py  prompts/script.md  prompts/scenes.md
reference/   original zipper prototype (approved look)
topics.yml   the queue (60 objects)
```
`episodes/zipper` is the acceptance test: with synthetic timings it renders pixel-identical to
`reference/` (`python pipeline/run.py stills zipper --synthetic --fracs 0.3,0.6,0.92`).
