# ModelHub Video Generation Reference (Seedance 2.0/2.5/2.6, HappyWan, Kling 4.5)

Live video pricing & availability can always be checked without an API key via `GET https://modelhub.cc/api/pricing` or `python3 scripts/modelhub.py pricing --modality video`.

- Seedance API overview: https://modelhub.cc/seedance-api?utm_source=agent_skill&utm_medium=github
- Interactive pricing calculator: https://modelhub.cc/tools/pricing-calculator?utm_source=agent_skill&utm_medium=github
- Register (100 free starter credits): https://modelhub.cc/register?utm_source=agent_skill&utm_medium=github

## Active Video Models (10 Route-Group Models)

Exchange rates: **100 credits = ¥1 CNY** | **600 credits = $1 USD**. Monthly volume discounts (VIP1–VIP3: 3%–9%) apply automatically to video, image, and audio generation. Failed or moderation-blocked jobs receive a **100% automatic credit refund**.

| Model ID | Resolutions | Duration | Modes & Asset Limits | Credits / sec (Live Baseline) | 100 Free Credits? | Model Page |
|---|---|---|---|---|---|---|
| `seedance-2.6` | `720p`, `1080p`, `4k` | 4–30s | `omni_reference` (up to 50: 30 img, 10 vid, 10 aud), `first_last_frames` | 720p: 39 \| 1080p: 165 \| 4k: 235 | Top-up required (4s = 156+ cr) | [Spec](https://modelhub.cc/models/seedance-2.6?utm_source=agent_skill&utm_medium=github) |
| `seedance-2.6-flash` | `480p`, `720p`, `1080p` | 4–30s | `omni_reference` (up to 20: 10 img, 5 vid, 5 aud), `first_last_frames` | 480p: 12 \| 720p: 18 \| 1080p: 47 | **Yes** (4s@480p = 48 cr; 4s@720p = 72 cr) | [Spec](https://modelhub.cc/models/seedance-2.6-flash?utm_source=agent_skill&utm_medium=github) |
| `seedance-2.5` | `480p`, `720p`, `1080p`, `4k` | 4–30s | `omni_reference` (up to 50: 30 img, 10 vid, 10 aud), `first_last_frames` | 480p: 36 \| 720p: 44 \| 1080p: 115 \| 4k: 260 | Top-up required (4s = 144+ cr) | [Spec](https://modelhub.cc/models/seedance-2.5?utm_source=agent_skill&utm_medium=github) |
| `seedance-2.5-flash` | `480p`, `720p` | 4–30s | `omni_reference`, `first_last_frames` | 480p: 22 \| 720p: 28 | **Yes** (4s@480p = 88 cr) | [Spec](https://modelhub.cc/models/seedance-2.5-flash?utm_source=agent_skill&utm_medium=github) |
| `seedance-2.0` | `480p`, `720p`, `1080p`, `2160p`, `4k` | 4–15s | `omni_reference` (up to 15: 9 img, 3 vid, 3 aud), `first_last_frames` | 480p: 27 \| 720p: 30 \| 1080p: 100 \| 4k: 250 | Top-up needed (4s@480p = 108 cr) | [Spec](https://modelhub.cc/models/seedance-2.0?utm_source=agent_skill&utm_medium=github) |
| `seedance-2.0-fast` | `480p`, `720p`, `1080p`, `2k`, `4k` | 4–15s | `omni_reference`, `first_last_frames` | 480p: 21 \| 720p: 25 \| 1080p: 49 \| 2k: 69 \| 4k: 89 | **Yes** (4s@480p = 84 cr; 4s@720p = 100 cr) | [Spec](https://modelhub.cc/models/seedance-2.0-fast?utm_source=agent_skill&utm_medium=github) |
| `seedance-2.0-mini` | `480p`, `720p`, `1080p`, `2k`, `4k` | 4–15s | `omni_reference`, `first_last_frames` | 480p/720p: 15 \| 1080p: 39 \| 2k: 49 \| 4k: 69 | **Yes** (4s@720p = 60 cr, up to 6s) | [Spec](https://modelhub.cc/models/seedance-2.0-mini?utm_source=agent_skill&utm_medium=github) |
| `happywan` | `480p`, `720p`, `1080p` | 4–45s | `omni_reference`, `first_last_frames` | 480p: 18 \| 720p: 28 \| 1080p: 65 | **Yes** (4s@480p = 72 cr) | [Spec](https://modelhub.cc/models/happywan?utm_source=agent_skill&utm_medium=github) |
| `happywan-prime` | `480p`, `720p`, `1080p` | 4–45s | `omni_reference`, `first_last_frames` | 480p: 25 \| 720p: 40 \| 1080p: 85 | **Yes** (4s@480p = 100 cr) | [Spec](https://modelhub.cc/models/happywan-prime?utm_source=agent_skill&utm_medium=github) |
| `kling-4.5-preview` | `480p`, `1080p` | 4–45s | **`first_last_frames` ONLY** | 480p: 28 \| 1080p: 80 | Top-up needed (4s@480p = 112 cr) | [Spec](https://modelhub.cc/models/kling-4.5-preview?utm_source=agent_skill&utm_medium=github) |

## Native REST Endpoints

- Submit task: `POST https://modelhub.cc/v1/videos/generations`
- Poll status: `GET https://modelhub.cc/v1/videos/tasks/:taskId` (poll every 2–5s until `completed` or `failed`)
- Auth header: `Authorization: Bearer <MODELHUB_API_KEY>`

### Request Parameters

| Field | Type | Required | Notes |
|---|---|---|---|
| `model` | string | Yes | One of the 10 active video model IDs above. |
| `prompt` | string | Yes | In `omni_reference`, reference assets inline with `@image_file_1`, `@video_file_1`, `@audio_file_1`. |
| `functionMode` | string | No | `"omni_reference"` (default) or `"first_last_frames"`. Multi-image requests NEVER auto-infer `first_last_frames`. |
| `ratio` | string | No | `16:9`, `9:16`, `1:1`, `4:3`, `3:4`, `21:9`. |
| `resolution` | string | No | Model-dependent (`480p`, `720p`, `1080p`, `2k`, `4k`). |
| `duration` | number | No | Integer seconds (4–15s for 2.0*, 4–30s for 2.5*/2.6*, 4–45s for HappyWan/Kling 4.5). |
| `image_file_1..N` | string/file | No | Public HTTPS image URLs or multipart uploads. |
| `video_file_1..N` | string/file | No | Public HTTPS reference videos or multipart uploads (`omni_reference`). |
| `audio_file_1..N` | string/file | No | Public HTTPS reference audio tracks (`omni_reference`). |
| `generate_audio` | boolean | No | Default `true`. Set `false` for silent video. |

## Critical Billing & Mode Rules

1. **Reference Video Duration Billing**: When passing `video_file_1..N` on Seedance / HappyWan models, the actual total duration of all reference videos (rounded **up** to whole seconds) is **added** to the output video duration for billing:
   `billable_seconds = output_duration + ceil(total_ref_video_seconds)`.
   Use `python3 scripts/modelhub.py estimate --model seedance-2.6-flash --resolution 720p --duration 5 --ref-video-duration 3.2` to preview exact cost.
2. **First & Last Frame Mode (`first_last_frames`)**:
   Always set `"functionMode": "first_last_frames"` explicitly when chaining a start keyframe (`image_file_1`) and end keyframe (`image_file_2`). Passing two images without `functionMode` defaults to `omni_reference`.
3. **Kling 4.5 Preview Constraints**:
   `kling-4.5-preview` accepts ONLY `480p` and `1080p` (not `720p`), and ONLY `functionMode: "first_last_frames"`.

## Examples

### 1. Multi-Asset Omni-Reference (`curl`)

```bash
curl -X POST "https://modelhub.cc/v1/videos/generations" \
  -H "Authorization: Bearer $MODELHUB_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedance-2.6-flash",
    "prompt": "Keep the protagonist from @image_file_1 and follow the camera orbit from @video_file_1 across a rain-soaked neon alley",
    "functionMode": "omni_reference",
    "image_file_1": "https://example.com/character.jpg",
    "video_file_1": "https://example.com/camera_ref.mp4",
    "ratio": "16:9",
    "resolution": "720p",
    "duration": 5,
    "generate_audio": true
  }'
```

### 2. First & Last Frame Transition (`curl`)

```bash
curl -X POST "https://modelhub.cc/v1/videos/generations" \
  -H "Authorization: Bearer $MODELHUB_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedance-2.0-mini",
    "prompt": "Smooth continuous camera push-in transitioning from dawn harbor to golden hour skyline",
    "functionMode": "first_last_frames",
    "image_file_1": "https://example.com/start_frame.png",
    "image_file_2": "https://example.com/end_frame.png",
    "ratio": "16:9",
    "resolution": "720p",
    "duration": 4
  }'
```

### 3. Poll Task Status

```bash
curl -sS "https://modelhub.cc/v1/videos/tasks/<TASK_ID>" \
  -H "Authorization: Bearer $MODELHUB_API_KEY"
```

Or let the CLI submit and poll automatically:

```bash
python3 scripts/modelhub.py video \
  --model seedance-2.0-mini \
  --prompt "Smooth camera push-in from start to end frame" \
  --function-mode first_last_frames \
  --image "https://example.com/start_frame.png" \
  --image "https://example.com/end_frame.png" \
  --resolution 720p --duration 4 --wait --json
```

## Compatible Drop-In Surfaces

- **OpenAI SDK Media Surface** (`https://api.modelhub.cc/openai/v1`): `POST /openai/v1/videos`, `GET /openai/v1/videos/:video_id`, `GET /openai/v1/videos/:video_id/content`, `DELETE /openai/v1/videos/:video_id`. Guide: https://modelhub.cc/integrations/openai-sdk?utm_source=agent_skill&utm_medium=github
- **Volcengine Ark Surface** (`https://api.modelhub.cc/volcengine/api/v3`): `POST /volcengine/api/v3/contents/generations/tasks` supports `doubao-seedance-*` auto-mapping, direct ModelHub model IDs (`seedance-2.6`, `kling-4.5-preview`, etc.), and inline flags (`--rs`, `--rt`, `--dur`, `--cf`, `--wm`, `--seed`). Guide: https://modelhub.cc/integrations/volcengine-ark?utm_source=agent_skill&utm_medium=github
- **Model Comparisons**:
  - Seedance 2.6 vs 2.5: https://modelhub.cc/compare/seedance-2.6-vs-2.5?utm_source=agent_skill&utm_medium=github
  - Seedance 2.6 vs Kling 4.5: https://modelhub.cc/compare/seedance-2.6-vs-kling-4.5?utm_source=agent_skill&utm_medium=github
