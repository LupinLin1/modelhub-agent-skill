# ModelHub Image & Audio Reference (Seedream 5.5, GPT Image 2/2.5/2.6, Nano Banana 2/3, Seed Audio 1.5)

Query real-time tiers without an API key via `python3 scripts/modelhub.py pricing --modality image` or `--modality audio`.

- Register (100 free starter credits): https://modelhub.cc/register?utm_source=agent_skill&utm_medium=github
- Live pricing: https://modelhub.cc/pricing?utm_source=agent_skill&utm_medium=github
- API quick-start: https://modelhub.cc/quick-start?utm_source=agent_skill&utm_medium=github

---

## 1. Image Generation Models (8 Active Models — All Starter-Eligible)

All 8 image models support text-to-image (`POST https://modelhub.cc/v1/images/generations`) and multi-image reference composition (`POST https://modelhub.cc/v1/images/compositions`). Resolution aliases `1080p`/`1440p`/`2160p` map to `1k`/`2k`/`4k`.

| Model ID | Resolutions | Quality Tiers | Max `image_count` | Live Credits / Image (Starter Baseline) | Model Page |
|---|---|---|---|---|---|
| `seedream-5.5` | `1.5k`, `2k`, `3k` | `default` | 8 | 1.5K: **9** \| 2K: 14 \| 3K: 30 | [Spec](https://modelhub.cc/models/seedream-5.5?utm_source=agent_skill&utm_medium=github) |
| `gpt-image-2.6-flare` | `1k`, `2k`, `4k` | `low`, `medium`, `high`, `xhigh`, `max` | 4 | 1K low: **12**, med: 18, high: 36, xhigh: 46, max: 88 \| 4K max: 140 | [Spec](https://modelhub.cc/models/gpt-image-2.6-flare?utm_source=agent_skill&utm_medium=github) |
| `gpt-image-2.6-sunburst` | `1k`, `2k`, `4k` | `low`, `medium`, `high`, `xhigh`, `max` | 4 | 1K low: **12**, med: 18, high: 36, xhigh: 46, max: 88 \| 4K max: 140 | [Spec](https://modelhub.cc/models/gpt-image-2.6-sunburst?utm_source=agent_skill&utm_medium=github) |
| `gpt-image-2.5-flare` | `1k`, `2k`, `4k` | `low`, `medium`, `high`, `xhigh`, `max` | 1 | 1K low: **9**, med: 12, high: 30, xhigh: 40, max: 80 \| 4K max: 120 | [Spec](https://modelhub.cc/models/gpt-image-2.5-flare?utm_source=agent_skill&utm_medium=github) |
| `gpt-image-2.5-sunburst` | `1k`, `2k`, `4k` | `low`, `medium`, `high`, `xhigh`, `max` | 1 | 1K low: **9**, med: 12, high: 30, xhigh: 40, max: 80 \| 4K max: 120 | [Spec](https://modelhub.cc/models/gpt-image-2.5-sunburst?utm_source=agent_skill&utm_medium=github) |
| `gpt-image-2` | `1k`, `2k`, `4k` | `low`, `medium`, `high` | 4 | 1K low: **5**, med: 9, high: 18 \| 2K low: 8 \| 4K high: 30 | [Spec](https://modelhub.cc/models/gpt-image-2?utm_source=agent_skill&utm_medium=github) |
| `nano-banana-3` | `1k`, `2k`, `4k`, `8k` | `default` | 4 | 1K: **26** \| 2K: 40 \| 4K: 75 \| 8K (`4320p`): 220 | [Spec](https://modelhub.cc/models/nano-banana-3?utm_source=agent_skill&utm_medium=github) |
| `nano-banana-2` | `512p`, `1k`, `2k`, `4k` | `default` | 1 | 512p: **10** \| 1K: 20 \| 2K: 30 \| 4K: 40 | [Spec](https://modelhub.cc/models/nano-banana-2?utm_source=agent_skill&utm_medium=github) |

Comparisons:
- Seedream 5.5 vs GPT Image 2.6: https://modelhub.cc/compare/seedream-5.5-vs-gpt-image-2.6?utm_source=agent_skill&utm_medium=github
- GPT Image 2.6 vs Nano Banana 3: https://modelhub.cc/compare/gpt-image-2.6-vs-nano-banana-3?utm_source=agent_skill&utm_medium=github

### Image Examples (`curl` & PowerShell)

#### Seedream 5.5 Text-to-Image (`curl`)

```bash
curl -X POST "https://modelhub.cc/v1/images/generations" \
  -H "Authorization: Bearer $MODELHUB_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedream-5.5",
    "prompt": "Editorial studio product photo of matte black espresso machine on warm limestone, soft directional daylight",
    "resolution": "2k",
    "ratio": "4:3",
    "image_count": 1
  }'
```

#### GPT Image 2.6 Flare (`PowerShell`)

```powershell
$headers = @{
  "Authorization" = "Bearer $env:MODELHUB_API_KEY"
  "Content-Type"  = "application/json"
}
$body = @{
  model       = "gpt-image-2.6-flare"
  prompt      = "Crisp commercial hero render of anodized titanium headphones, clean shadow on pale concrete"
  resolution  = "2k"
  quality     = "medium"
  ratio       = "16:9"
  image_count = 1
} | ConvertTo-Json

Invoke-RestMethod -Method Post `
  -Uri "https://modelhub.cc/v1/images/generations" `
  -Headers $headers `
  -Body $body
```

#### Multi-Image Reference Composition (`POST /v1/images/compositions`)

```bash
curl -X POST "https://modelhub.cc/v1/images/compositions" \
  -H "Authorization: Bearer $MODELHUB_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "nano-banana-3",
    "prompt": "Place the ceramic bottle from the first image onto the oak table from the second image with natural morning window light",
    "resolution": "2k",
    "ratio": "1:1",
    "image_file_1": "https://example.com/bottle.png",
    "image_file_2": "https://example.com/oak_table.jpg"
  }'
```

---

## 2. Audio Generation & Processing (`seed-audio-1.5`)

Model page: https://modelhub.cc/models/seed-audio-1.5?utm_source=agent_skill&utm_medium=github

- Submit task: `POST https://modelhub.cc/v1/audio/generations` (JSON or multipart)
- List TTS voices (authenticated): `GET https://modelhub.cc/v1/audio/voices`
- Poll task: `GET https://modelhub.cc/v1/audio/tasks/:task_id` (returns `outputs.audio_urls` / `outputs.video_url`, `billing.settled_credits`, and `billing.refunded_credits`)

### Live Rates & Required Parameters by Mode

| `mode` | Billing Rate | Required Fields | Important Constraints |
|---|---|---|---|
| `tts` | `0.5 cr/s` | `model`, `mode: "tts"`, `voice_id`, `text` (or `prompt`) | Fetch valid `voice_id` from `GET /v1/audio/voices` first. Pass `max_duration_seconds` (1–360) to cap upfront credit reserve; unused delta is auto-refunded. Supports optional `audio_config` (`format`, `sample_rate`, `speech_rate`, `pitch_rate`, `emotion`, `emotion_scale`). |
| `omni_dubbing` | `0.5 cr/s` (audio-only) / `2.4 cr/s` (with video) | `model`, `mode: "omni_dubbing"`, `prompt` | Supports `@image_file_1`, `@video_file_1`, `@audio_file_1..6` references. **`image_file_1` (max 1) is mutually exclusive with `video_file_1` and `audio_file_1..6`**. Max 6 reference audio clips (2–30s each, total <= 180s). |
| `video_translation` | `2.0 cr/s` | `model`, `mode: "video_translation"`, `video_file_1`, `target_language` | Source video `mp4`/`mov`, 4–360s, <= 200MB. 30 supported language codes: `zh`, `en`, `ja`, `ko`, `es-MX`, `de`, `fr`, `pt-BR`, `th`, `id`, `vi`, `ms`, `ar`, `es-ES`, `pt-PT`, `fil`, `it`, `ru`, `nl`, `pl`, `tr`, `sv`, `fi`, `da`, `no`, `cs`, `hu`, `el`, `ro`, `hi`. |
| `audio_separation` | `0.2 cr/s` | `model`, `mode: "audio_separation"`, `prompt`, plus `audio_file_1` or `video_file_1` | Single audio input 2–360s (<= 90MB, wav/mp3) or video (<= 200MB). Outputs up to 6 separated stems (`mp3`). |

### Seed Audio 1.5 Examples (`curl` & PowerShell)

#### Step A: List Available Voices + Run TTS (`curl`)

```bash
# 1. Fetch valid voice IDs
curl -sS "https://modelhub.cc/v1/audio/voices" \
  -H "Authorization: Bearer $MODELHUB_API_KEY"

# 2. Submit TTS job (tight max_duration_seconds avoids excess pre-reservation)
curl -X POST "https://modelhub.cc/v1/audio/generations" \
  -H "Authorization: Bearer $MODELHUB_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seed-audio-1.5",
    "mode": "tts",
    "voice_id": "<VOICE_ID_FROM_VOICES_ENDPOINT>",
    "text": "Hello from ModelHub Seed Audio 1.5.",
    "max_duration_seconds": 15
  }'

# 3. Poll until completed
curl -sS "https://modelhub.cc/v1/audio/tasks/<TASK_ID>" \
  -H "Authorization: Bearer $MODELHUB_API_KEY"
```

#### Step B: Video Translation (`PowerShell`)

```powershell
$headers = @{
  "Authorization" = "Bearer $env:MODELHUB_API_KEY"
  "Content-Type"  = "application/json"
}
$body = @{
  model           = "seed-audio-1.5"
  mode            = "video_translation"
  video_file_1    = "https://example.com/product_demo.mp4"
  target_language = "en"
} | ConvertTo-Json

$job = Invoke-RestMethod -Method Post `
  -Uri "https://modelhub.cc/v1/audio/generations" `
  -Headers $headers `
  -Body $body

# Poll task status
Invoke-RestMethod -Method Get `
  -Uri "https://modelhub.cc/v1/audio/tasks/$($job.task_id)" `
  -Headers @{ "Authorization" = "Bearer $env:MODELHUB_API_KEY" }
```

#### Step C: Audio Stem Separation (`curl`)

```bash
curl -X POST "https://modelhub.cc/v1/audio/generations" \
  -H "Authorization: Bearer $MODELHUB_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seed-audio-1.5",
    "mode": "audio_separation",
    "prompt": "Separate lead vocals, background music, and ambient street noise into individual tracks",
    "audio_file_1": "https://example.com/interview_clip.mp3"
  }'
```
