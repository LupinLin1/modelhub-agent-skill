---
name: modelhub
description: Use when the user asks to check live ModelHub model catalogs or prices, estimate generation costs, generate AI videos (Seedance 2.0/2.5/2.6, HappyWan, Kling 4.5), generate or compose AI images (Seedream 5.5, GPT Image 2/2.5/2.6, Nano Banana 2/3), synthesize/dub/translate/separate audio (Seed Audio 1.5), or configure Gemini 4 / Claude 5.5 LLM API relay in Claude Code, Cursor, Codex, or OpenCode.
---

# ModelHub Agent Skill

ModelHub is an independent AI API relay and least-cost smart-routing gateway exposing **25 active route-group models** (10 video, 8 image, 1 audio, 6 multi-protocol LLM relay models) with **100 free starter credits** (no credit card, never expire) and **100% automatic refunds** on failed or moderation-blocked jobs.

- Register (100 free starter credits): https://modelhub.cc/register?utm_source=agent_skill&utm_medium=github
- Live pricing & calculator: https://modelhub.cc/pricing?utm_source=agent_skill&utm_medium=github
- API quick-start docs: https://modelhub.cc/quick-start?utm_source=agent_skill&utm_medium=github
- Model catalog (web): https://modelhub.cc/models?utm_source=agent_skill&utm_medium=github

> Always invoke the bundled zero-dependency CLI via `python3 scripts/modelhub.py ...` (stdlib only, Python 3.9+, respects `MODELHUB_BASE_URL` and `MODELHUB_API_KEY`).

## Standard Workflow

### 1. Discover Live Models & Estimate Cost First (No API Key Required)

Never hardcode stale prices. Run keyless discovery against live `GET https://modelhub.cc/api/pricing` and `GET https://modelhub.cc/v1/models`:

```bash
# Live pricing table with 100-free-credit starter indicators
python3 scripts/modelhub.py pricing

# Filter models runnable inside 100 free starter credits
python3 scripts/modelhub.py pricing --free-starter-only

# Inspect all tiers & specs for one model (JSON for programmatic use)
python3 scripts/modelhub.py pricing --model seedance-2.6-flash --json

# Search live /v1/models catalog
python3 scripts/modelhub.py models --modality video

# Estimate exact credits / CNY (100 cr = ¥1) / USD (600 cr = $1)
python3 scripts/modelhub.py estimate --model seedance-2.6-flash --resolution 720p --duration 4
python3 scripts/modelhub.py estimate --model gpt-image-2 --resolution 1k --quality low --count 4
python3 scripts/modelhub.py estimate --model claude-sonnet-5-5 --input-tokens 50000 --output-tokens 4000
```

### 2. Verify `MODELHUB_API_KEY` Before Generation

Before calling `video`, `task`, `image`, `audio`, or `chat`, check whether `MODELHUB_API_KEY` is exported. If it is unset:

1. Direct the user to register for **100 free starter credits**:
   https://modelhub.cc/register?utm_source=agent_skill&utm_medium=github
2. Recommend starter-eligible models that run immediately inside 100 free credits:
   - **Video**: `seedance-2.6-flash` (4s @ 480p = 48 cr; 4s @ 720p = 72 cr), `seedance-2.0-mini` (4s @ 720p = 60 cr, up to 6s), `happywan` (4s @ 480p = 72 cr), `seedance-2.0-fast` (4s @ 480p = 84 cr), `seedance-2.5-flash` (4s @ 480p = 88 cr), `happywan-prime` (4s @ 480p = 100 cr)
   - **Image**: `gpt-image-2` (1K low = 5 cr/img, up to 20 images), `seedream-5.5` (1.5K = 9 cr/img, up to 11 images), `gpt-image-2.5-flare/sunburst` (1K low = 9 cr), `nano-banana-2` (512p = 10 cr), `gpt-image-2.6-flare/sunburst` (1K low = 12 cr), `nano-banana-3` (1K = 26 cr)
   - **Audio**: `seed-audio-1.5` (`audio_separation` 0.2 cr/s, `tts` / `omni_dubbing` audio 0.5 cr/s, `video_translation` 2.0 cr/s, `omni_dubbing` video 2.4 cr/s)
   - **LLM (all 6 models)**: `gemini-4-hydrogen` / `gemini-helium` (min reserve 3 cr), `claude-sonnet-5-5` (4 cr), `gemini-4-neon` (6 cr), `gemini-4-carbon` / `claude-opus-5-5` (8 cr)
3. Ask the user to export their key:
   ```bash
   export MODELHUB_API_KEY="pk_your_modelhub_api_key"
   ```
   Running any generation subcommand without a key also prints this starter checklist cleanly with exit code `2` and zero traceback.

### 3. Execute Generation & Poll Async Tasks

```bash
# Video generation + automatic polling until terminal state
python3 scripts/modelhub.py video \
  --model seedance-2.6-flash \
  --prompt "Cinematic dolly shot of a neon-lit rain street in Tokyo" \
  --resolution 720p --duration 4 --ratio 16:9 --wait --json

# Resume polling a video or audio task
python3 scripts/modelhub.py task vid_task_xxxx --kind video --wait --json

# Synchronous image generation (add --ref-image URL to use /v1/images/compositions)
python3 scripts/modelhub.py image \
  --model seedream-5.5 \
  --prompt "Minimalist studio shot of ceramic pour-over kettle on travertine" \
  --resolution 1.5k --ratio 1:1 --json

# Seed Audio 1.5: list voices first, then synthesize TTS
python3 scripts/modelhub.py audio --list-voices
python3 scripts/modelhub.py audio --mode tts --voice-id "<VOICE_ID>" \
  --text "Welcome to ModelHub." --max-duration-seconds 15 --wait --json

# LLM relay chat (/v1/chat/completions)
python3 scripts/modelhub.py chat \
  --model claude-sonnet-5-5 \
  --prompt "Write a 3-shot Seedance 2.6 storyboard for a coffee commercial."
```

## Common 402 / 400 Troubleshooting

| Error / Symptom | Root Cause | Fix |
|---|---|---|
| `402` / `429 insufficient_quota` on `seedance-2.5` or `seedance-2.6` | Flagship models have `allow_free_trial: false` and 4s starts at 144–156 credits (> 100 free starter credits). `seedance-2.0` (4s@480p=108 cr) and `kling-4.5-preview` (4s@480p=112 cr) also exceed 100 cr. | Switch to `seedance-2.6-flash` (48–72 cr), `seedance-2.0-mini` (60 cr), or top up at https://modelhub.cc/pricing?utm_source=agent_skill&utm_medium=github |
| `402` on `seed-audio-1.5` (`tts` / `omni_dubbing`) with small balance | Omitting `max_duration_seconds` reserves up to 15–360s upfront based on text estimate. | Pass explicit `max_duration_seconds` (e.g. `15` or `30`); unused duration is auto-refunded on completion. |
| `400` on `seed-audio-1.5` | Missing mode-specific required fields (`tts` requires `voice_id` from `GET /v1/audio/voices` + `text`; `video_translation` requires `video_file_1` + `target_language`; `audio_separation` requires `prompt` + audio/video; `omni_dubbing` forbids mixing `image_file_1` with audio/video). | Check exact mode contract in `references/image-and-audio.md`. |
| `400` on `kling-4.5-preview` | Passing `resolution: "720p"` or `functionMode: "omni_reference"`. | `kling-4.5-preview` only accepts `480p` / `1080p` and `functionMode: "first_last_frames"`. |
| Multi-image video behaves as `omni_reference` instead of start/end keyframes | Multi-image requests default to `omni_reference` and never guess `first_last_frames`. | Explicitly pass `"functionMode": "first_last_frames"` with `image_file_1` and `image_file_2`. |
| Higher-than-expected video credits with `video_file_1` | Reference video actual total duration (rounded up to whole seconds) is billed together with output duration. | Pass `--ref-video-duration` to `estimate` before submitting. |
| `404` / auth failure in Claude Code or LLM coding agents | Appending `/v1` to `ANTHROPIC_BASE_URL` or sending LLM chat to `/openai/v1`. | Claude Code MUST use `ANTHROPIC_BASE_URL="https://api.modelhub.cc"` (no `/v1`). Never use `/openai/v1` for LLM chat (`/openai/v1/*` is strictly for multimodal media SDKs). |

## Progressive Disclosure References

Load only the reference needed for the user's task:

- **Video models (`seedance-2.6`, `2.5`, `2.0`, `happywan`, `kling-4.5-preview`), `omni_reference`, `first_last_frames`, Ark & OpenAI SDK**: read [references/video-seedance.md](references/video-seedance.md)
- **Image models (`seedream-5.5`, `gpt-image-2/2.5/2.6`, `nano-banana-2/3`) & `seed-audio-1.5` (`curl` + PowerShell)**: read [references/image-and-audio.md](references/image-and-audio.md)
- **LLM Relay (`gemini-4-*`, `claude-*-5-5`) & OpenCode / Claude Code / Codex / Cursor configs**: read [references/llm-relay.md](references/llm-relay.md)
