# ModelHub Official Agent Skill

Official Agent Skill for [**ModelHub**](https://modelhub.cc/?utm_source=agent_skill&utm_medium=github) — give AI coding agents one-command access to live model catalogs, real-time pricing, cost estimation, and generation across **25 active models**:

- **Video (10)**: Seedance 2.6 / 2.6 Flash, Seedance 2.5 / 2.5 Flash, Seedance 2.0 / Fast / Mini, HappyWan / Prime, Kling 4.5 Preview
- **Image (8)**: Seedream 5.5, GPT Image 2.6 / 2.5 (Flare & Sunburst), GPT Image 2, Nano Banana 3 (up to 8K) & Nano Banana 2
- **Audio (1)**: Seed Audio 1.5 (`omni_dubbing`, `tts`, `video_translation` 30 languages, `audio_separation` up to 6 tracks)
- **LLM Relay (6)**: Gemini 4 (`gemini-4-neon`, `gemini-4-carbon`, `gemini-4-hydrogen`, `gemini-helium`) & Claude 5.5 (`claude-opus-5-5`, `claude-sonnet-5-5`) across OpenAI, Anthropic & Gemini Native protocols

> New accounts get **100 free starter credits** (no credit card, never expire, 100% automatic refund on failures):
> [**Register for 100 Free Credits →**](https://modelhub.cc/register?utm_source=agent_skill&utm_medium=github) · [**Live Pricing →**](https://modelhub.cc/pricing?utm_source=agent_skill&utm_medium=github) · [**API Quick Start →**](https://modelhub.cc/quick-start?utm_source=agent_skill&utm_medium=github)

---

## Try Immediately Without an API Key

The bundled Python 3.9+ CLI uses **zero third-party dependencies** (standard library only). `pricing`, `models`, and `estimate` query live `https://modelhub.cc/api/pricing` and `https://modelhub.cc/v1/models` with **no API key required**:

```bash
# 1. View live pricing and which models run inside 100 free starter credits
python3 skills/modelhub/scripts/modelhub.py pricing

# 2. Filter only models runnable on 100 free starter credits
python3 skills/modelhub/scripts/modelhub.py pricing --free-starter-only

# 3. Search live /v1/models catalog
python3 skills/modelhub/scripts/modelhub.py models --modality video

# 4. Estimate exact credits, CNY (100 cr = ¥1), and USD (600 cr = $1)
python3 skills/modelhub/scripts/modelhub.py estimate --model seedance-2.6-flash --resolution 720p --duration 4
python3 skills/modelhub/scripts/modelhub.py estimate --model gpt-image-2 --resolution 1k --quality low --count 10
python3 skills/modelhub/scripts/modelhub.py estimate --model claude-sonnet-5-5 --input-tokens 50000 --output-tokens 4000
```

When ready to run generations (`video`, `image`, `audio`, `chat`), grab your **100 free starter credits** at [modelhub.cc/register](https://modelhub.cc/register?utm_source=agent_skill&utm_medium=github) and export your key:

```bash
export MODELHUB_API_KEY="pk_your_modelhub_api_key"
python3 skills/modelhub/scripts/modelhub.py video \
  --model seedance-2.6-flash \
  --prompt "Cinematic rain-soaked neon street in Tokyo, slow dolly forward" \
  --resolution 720p --duration 4 --wait
```

---

## Install Across AI Coding Agents

### One-Line Install (Recommended — Works Across Most Agents)

```bash
npx skills add LupinLin1/modelhub-agent-skill
```

### Manual / Per-Agent Installation

| Agent / IDE | Install Location / Command |
|---|---|
| **Claude Code** | `git clone https://github.com/LupinLin1/modelhub-agent-skill ~/.claude/skills/modelhub` (or project `.claude/skills/modelhub`) |
| **Cursor** | `git clone https://github.com/LupinLin1/modelhub-agent-skill ~/.cursor/skills/modelhub` (or `.cursor/skills/modelhub`) |
| **Codex CLI** | `git clone https://github.com/LupinLin1/modelhub-agent-skill ~/.agents/skills/modelhub` |
| **OpenCode** | `git clone https://github.com/LupinLin1/modelhub-agent-skill ~/.config/opencode/skills/modelhub` |
| **Antigravity** | `git clone https://github.com/LupinLin1/modelhub-agent-skill ~/.gemini/config/skills/modelhub` (or `~/.agents/skills/modelhub`) |
| **Windsurf** | `git clone https://github.com/LupinLin1/modelhub-agent-skill ~/.codeium/windsurf/skills/modelhub` |

Need to route your agent's own LLM calls through ModelHub (`claude-sonnet-5-5`, `gemini-4-neon`, etc.)? See [skills/modelhub/references/llm-relay.md](skills/modelhub/references/llm-relay.md) or the [LLM Relay Integration Guide](https://modelhub.cc/integrations/llm-relay?utm_source=agent_skill&utm_medium=github).

---

## Repository Structure

```text
.
├── SKILL.md                                  # Root skill entrypoint (for direct git clone installs)
├── skills/
│   └── modelhub/
│       ├── SKILL.md                          # Canonical Agent Skill entrypoint (for `npx skills add`)
│       ├── references/
│       │   ├── video-seedance.md             # Seedance 2.0/2.5/2.6, HappyWan, Kling 4.5, Ark & OpenAI SDK
│       │   ├── image-and-audio.md            # Seedream 5.5, GPT Image 2/2.5/2.6, Nano Banana 2/3, Seed Audio 1.5
│       │   └── llm-relay.md                  # OpenAI / Anthropic / Gemini Native + Claude Code / OpenCode / Codex / Cursor
│       └── scripts/
│           └── modelhub.py                   # Zero-dependency Python 3.9+ CLI (models/pricing/estimate/video/task/image/audio/chat)
├── tests/                                    # unittest suite (frontmatter, UTM audit, CLI unit tests, live API smoke test)
└── .github/workflows/ci.yml                  # Automated CI on Python 3.9 & 3.12
```

---

## 中文 Quick Start（快速上手）

无需配置 API Key 即可实时查询 ModelHub 全部 25 个在线模型（Seedance 2.0/2.5/2.6、Seedream 5.5、GPT Image 2.6、Nano Banana 3、Seed Audio 1.5、Gemini 4、Claude 5.5）价格与试跑预算：

```bash
# 一键安装到 Claude Code / Cursor / Codex / OpenCode / Antigravity / Windsurf
npx skills add LupinLin1/modelhub-agent-skill

# 免 Key 实时查价，并标明 100 免费入门积分可直接试跑的模型（100 积分 = ¥1）
python3 skills/modelhub/scripts/modelhub.py pricing --free-starter-only

# 免 Key 精确估算成本（含参考视频合并计费）
python3 skills/modelhub/scripts/modelhub.py estimate --model seedance-2.6-flash --resolution 720p --duration 4
```

注册即送 **100 免费入门积分**（永久不过期、失败/审核拦截 100% 自动退还积分）：
- 注册领取免费积分：https://modelhub.cc/register?utm_source=agent_skill&utm_medium=github
- 实时价格与计算器：https://modelhub.cc/pricing?utm_source=agent_skill&utm_medium=github
- 快速接入文档：https://modelhub.cc/quick-start?utm_source=agent_skill&utm_medium=github

配置 Key 后即可直接通过 Agent 或 CLI 生成视频、图片、音频或调用 LLM：

```bash
export MODELHUB_API_KEY="pk_your_modelhub_api_key"
python3 skills/modelhub/scripts/modelhub.py image --model seedream-5.5 --prompt "极简陶瓷手冲咖啡壶产品摄影" --resolution 1.5k
```

---

## Running Tests Locally

```bash
python3 -m unittest discover -s tests -v
```

Set `SKIP_LIVE_TESTS=1` to skip the live `https://modelhub.cc/api/pricing` and `/v1/models` smoke tests in offline environments.

## License

[MIT](LICENSE)
