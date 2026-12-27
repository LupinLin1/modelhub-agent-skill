# ModelHub Multi-Protocol LLM Relay Reference (Gemini 4 & Claude 5.5)

All 6 active LLM relay models share your ModelHub API key and credit balance, support **OpenAI**, **Anthropic**, and **Gemini Native** protocols with SSE streaming, and are **directly runnable on 100 free starter credits**.

- LLM Relay Integration Guide: https://modelhub.cc/integrations/llm-relay?utm_source=agent_skill&utm_medium=github
- Register (100 free starter credits): https://modelhub.cc/register?utm_source=agent_skill&utm_medium=github
- Live LLM rates: `python3 scripts/modelhub.py pricing --modality llm` or https://modelhub.cc/pricing?utm_source=agent_skill&utm_medium=github

## Active LLM Models (6 Models)

Formula: `cny_per_1m = official_usd_per_1m * multiplier`; `credits_per_1m = cny_per_1m * 100` (minimum 1 credit per billable request; unused pre-reserved credits are refunded automatically).

| Model ID | Context / Max Output | Reasoning Efforts | Input / Output (cr per 1M) | Cache Read / Write (cr per 1M) | Min Reserve | Model Page |
|---|---|---|---|---|---|---|
| `gemini-4-neon` | 1,048,576 / 65,536 | `low`–`xhigh` | 300 / 1,500 | 15 / 0 | 6 cr | [Spec](https://modelhub.cc/models/gemini-4-neon?utm_source=agent_skill&utm_medium=github) |
| `gemini-4-carbon` | 1,048,576 / 65,536 | `low`–`high` | 400 / 2,000 | 20 / 0 | 8 cr | [Spec](https://modelhub.cc/models/gemini-4-carbon?utm_source=agent_skill&utm_medium=github) |
| `gemini-4-hydrogen` | 1,048,576 / 65,536 | `low`–`xhigh` | 150 / 750 | 7.5 / 0 | 3 cr | [Spec](https://modelhub.cc/models/gemini-4-hydrogen?utm_source=agent_skill&utm_medium=github) |
| `gemini-helium` | 1,048,576 / 65,536 | `low`–`xhigh` | 150 / 750 | 7.5 / 0 | 3 cr | [Spec](https://modelhub.cc/models/gemini-helium?utm_source=agent_skill&utm_medium=github) |
| `claude-opus-5-5` | 200,000 / 32,768 | `low`–`high` | 400 / 2,000 | 20 / 500 | 8 cr | [Spec](https://modelhub.cc/models/claude-opus-5-5?utm_source=agent_skill&utm_medium=github) |
| `claude-sonnet-5-5` | 200,000 / 32,768 | `low`–`high` | 200 / 1,000 | 10 / 250 | 4 cr | [Spec](https://modelhub.cc/models/claude-sonnet-5-5?utm_source=agent_skill&utm_medium=github) |

## Protocol Endpoints & Hard Boundaries

> **Critical Protocol Boundary**:
> 1. **NEVER** use `/openai/v1` for LLM chat (`/openai/v1/*` is strictly for multimodal OpenAI SDK image/video endpoints).
> 2. In **Claude Code**, set `ANTHROPIC_BASE_URL="https://api.modelhub.cc"` and **NEVER append `/v1`** (Claude Code appends `/v1/messages` automatically).

| Protocol | Base URL / Endpoint | Auth Header |
|---|---|---|
| OpenAI Chat Completions | `POST https://modelhub.cc/v1/chat/completions` (or `https://api.modelhub.cc/v1/chat/completions`) | `Authorization: Bearer pk_...` |
| OpenAI Responses API | `POST https://modelhub.cc/v1/responses` (or `https://api.modelhub.cc/v1/responses`) | `Authorization: Bearer pk_...` |
| Anthropic Messages | `POST https://modelhub.cc/v1/messages` or `POST https://modelhub.cc/anthropic/v1/messages` | `x-api-key: pk_...` (or Bearer) + `anthropic-version: 2023-06-01` |
| Gemini Native | `GET https://modelhub.cc/v1beta/models`, `POST https://modelhub.cc/v1beta/models/:model:generateContent`, `:streamGenerateContent` | `x-goog-api-key: pk_...` (or Bearer) |

## AI Coding Agent Configurations

### 1. Claude Code (Anthropic Messages — No `/v1`)

```bash
export ANTHROPIC_BASE_URL="https://api.modelhub.cc"
export ANTHROPIC_API_KEY="pk_your_modelhub_api_key"
export ANTHROPIC_MODEL="claude-sonnet-5-5"
claude
```

### 2. OpenCode (`~/.config/opencode/opencode.json`)

```json
{
  "$schema": "https://opencode.ai/config.json",
  "provider": {
    "modelhub": {
      "npm": "@ai-sdk/openai-compatible",
      "name": "ModelHub",
      "options": {
        "baseURL": "https://api.modelhub.cc/v1",
        "apiKey": "{env:MODELHUB_API_KEY}"
      },
      "models": {
        "claude-sonnet-5-5": { "name": "Claude Sonnet 5.5" },
        "claude-opus-5-5": { "name": "Claude Opus 5.5" },
        "gemini-4-neon": { "name": "Gemini 4 Neon" },
        "gemini-4-carbon": { "name": "Gemini 4 Carbon" }
      }
    }
  }
}
```

### 3. Codex CLI (`~/.codex/config.toml`)

```toml
model_provider = "modelhub"
model = "gemini-4-neon"

[model_providers.modelhub]
name = "ModelHub"
base_url = "https://api.modelhub.cc/v1"
env_key = "MODELHUB_API_KEY"
wire_api = "responses"
```

### 4. Cursor

1. Open **Settings → Models → OpenAI API Key**.
2. Toggle **Override OpenAI Base URL** and enter `https://api.modelhub.cc/v1`.
3. Paste your ModelHub `pk_...` API key and add custom model IDs: `claude-sonnet-5-5`, `claude-opus-5-5`, `gemini-4-neon`, `gemini-4-carbon`.

## Direct Protocol cURL Examples

### OpenAI Chat Completions

```bash
curl -X POST "https://modelhub.cc/v1/chat/completions" \
  -H "Authorization: Bearer $MODELHUB_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemini-4-neon",
    "reasoning_effort": "medium",
    "messages": [{"role": "user", "content": "Compare Seedance 2.6 Flash vs Seedance 2.0 Mini for 16:9 social ads."}]
  }'
```

### Anthropic Messages

```bash
curl -X POST "https://modelhub.cc/v1/messages" \
  -H "x-api-key: $MODELHUB_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "claude-sonnet-5-5",
    "max_tokens": 1024,
    "messages": [{"role": "user", "content": "Write a concise Python retry wrapper for async video polling."}]
  }'
```

### Gemini Native (`generateContent`)

```bash
curl -X POST "https://modelhub.cc/v1beta/models/gemini-4-hydrogen:generateContent" \
  -H "x-goog-api-key: $MODELHUB_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "contents": [{"role": "user", "parts": [{"text": "Summarize key parameters for Seed Audio 1.5."}]}]
  }'
```
