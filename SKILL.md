---
name: modelhub
description: Use when the user asks to check live ModelHub model catalogs or prices, estimate generation costs, generate AI videos (Seedance 2.0/2.5/2.6, HappyWan, Kling 4.5), generate or compose AI images (Seedream 5.5, GPT Image 2/2.5/2.6, Nano Banana 2/3), synthesize/dub/translate/separate audio (Seed Audio 1.5), or configure Gemini 4 / Claude 5.5 LLM API relay in Claude Code, Cursor, Codex, or OpenCode.
---

# ModelHub Agent Skill

> Canonical skill bundle lives in [skills/modelhub/SKILL.md](skills/modelhub/SKILL.md). This root entrypoint ensures manual `git clone` installations (e.g. `~/.claude/skills/modelhub`) discover the skill directly with valid relative paths.

ModelHub is an independent AI API relay and least-cost smart-routing gateway exposing **25 active route-group models** (10 video, 8 image, 1 audio, 6 multi-protocol LLM relay models) with **100 free starter credits** (no credit card, never expire) and **100% automatic refunds** on failed or moderation-blocked jobs.

- Register (100 free starter credits): https://modelhub.cc/register?utm_source=agent_skill&utm_medium=github
- Live pricing & calculator: https://modelhub.cc/pricing?utm_source=agent_skill&utm_medium=github
- API quick-start docs: https://modelhub.cc/quick-start?utm_source=agent_skill&utm_medium=github
- Model catalog (web): https://modelhub.cc/models?utm_source=agent_skill&utm_medium=github

## Standard Workflow

### 1. Discover Live Models & Estimate Cost First (No API Key Required)

```bash
python3 skills/modelhub/scripts/modelhub.py pricing
python3 skills/modelhub/scripts/modelhub.py pricing --free-starter-only
python3 skills/modelhub/scripts/modelhub.py models --modality video
python3 skills/modelhub/scripts/modelhub.py estimate --model seedance-2.6-flash --resolution 720p --duration 4
```

### 2. Check `MODELHUB_API_KEY` Before Generation

If `MODELHUB_API_KEY` is unset, direct the user to register for **100 free starter credits** at https://modelhub.cc/register?utm_source=agent_skill&utm_medium=github and export:

```bash
export MODELHUB_API_KEY="pk_your_modelhub_api_key"
```

Starter-eligible models runnable immediately within 100 free credits:
- **Video**: `seedance-2.6-flash` (48–72 cr/4s), `seedance-2.0-mini` (60 cr/4s), `happywan` (72 cr/4s), `seedance-2.0-fast` (84 cr/4s), `seedance-2.5-flash` (88 cr/4s), `happywan-prime` (100 cr/4s)
- **Image**: `gpt-image-2` (from 5 cr), `seedream-5.5` (from 9 cr), `gpt-image-2.5-*` (from 9 cr), `nano-banana-2` (from 10 cr), `gpt-image-2.6-*` (from 12 cr), `nano-banana-3` (from 26 cr)
- **Audio**: `seed-audio-1.5` (0.2–2.4 cr/s)
- **LLM**: All 6 models (`gemini-4-neon`, `gemini-4-carbon`, `gemini-4-hydrogen`, `gemini-helium`, `claude-opus-5-5`, `claude-sonnet-5-5`)

### 3. Execute Generation & Poll Async Tasks

```bash
python3 skills/modelhub/scripts/modelhub.py video --model seedance-2.6-flash --prompt "Neon rain in Tokyo" --resolution 720p --duration 4 --wait --json
python3 skills/modelhub/scripts/modelhub.py task <task_id> --kind video --wait --json
python3 skills/modelhub/scripts/modelhub.py image --model seedream-5.5 --prompt "Minimalist ceramic kettle" --resolution 1.5k --json
python3 skills/modelhub/scripts/modelhub.py chat --model claude-sonnet-5-5 --prompt "Draft a 3-shot Seedance prompt."
```

## Common 402 / 400 Troubleshooting

- **402 on `seedance-2.5` / `seedance-2.6`**: Require paid balance (`allow_free_trial: false`, 144–156+ cr/4s). Use `seedance-2.6-flash` or `seedance-2.0-mini` on 100 free credits, or top up at https://modelhub.cc/pricing?utm_source=agent_skill&utm_medium=github.
- **400/402 on `seed-audio-1.5`**: Pass explicit `mode` (`tts` needs `voice_id` from `GET /v1/audio/voices`; `video_translation` needs `video_file_1` + `target_language`; `audio_separation` needs `prompt` + audio/video) and set `max_duration_seconds` to cap pre-reserve.
- **400 on `kling-4.5-preview`**: Only supports `480p` / `1080p` and `functionMode: "first_last_frames"`.
- **Claude Code / LLM Relay**: Set `ANTHROPIC_BASE_URL="https://api.modelhub.cc"` (never append `/v1`). Never send LLM chat to `/openai/v1`.

## Detailed References

- Video (Seedance 2.0/2.5/2.6, HappyWan, Kling 4.5): [skills/modelhub/references/video-seedance.md](skills/modelhub/references/video-seedance.md)
- Image (Seedream 5.5, GPT Image 2/2.5/2.6, Nano Banana 2/3) & Audio (`seed-audio-1.5`): [skills/modelhub/references/image-and-audio.md](skills/modelhub/references/image-and-audio.md)
- LLM Relay (OpenAI / Anthropic / Gemini + OpenCode / Claude Code / Codex / Cursor): [skills/modelhub/references/llm-relay.md](skills/modelhub/references/llm-relay.md)
