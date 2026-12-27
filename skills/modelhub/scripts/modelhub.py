#!/usr/bin/env python3
"""ModelHub official zero-dependency CLI for AI coding agents.

Zero third-party dependencies (Python 3.9+ stdlib only).
Works without MODELHUB_API_KEY for `pricing`, `models`, and `estimate`.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional, Sequence, Tuple

DEFAULT_BASE_URL = "https://modelhub.cc"
UTM_PARAMS = "utm_source=agent_skill&utm_medium=github"
REGISTER_URL = f"https://modelhub.cc/register?{UTM_PARAMS}"
PRICING_URL = f"https://modelhub.cc/pricing?{UTM_PARAMS}"
DOCS_URL = f"https://modelhub.cc/quick-start?{UTM_PARAMS}"
MODELS_WEB_URL = f"https://modelhub.cc/models?{UTM_PARAMS}"
TOPUP_URL = f"https://modelhub.cc/pricing?{UTM_PARAMS}"

USER_AGENT = "modelhub-agent-skill/1.0 (+https://github.com/LupinLin1/modelhub-agent-skill)"
TERMINAL_STATUSES = {"completed", "succeeded", "failed", "cancelled", "canceled", "error"}
SUCCESS_STATUSES = {"completed", "succeeded"}

FALLBACK_STARTER_EXAMPLES = [
    {"model": "seedance-2.6-flash", "modality": "video", "sample": "4s @ 480p = 48 cr | 4s @ 720p = 72 cr"},
    {"model": "seedance-2.0-mini", "modality": "video", "sample": "4s @ 720p = 60 cr (up to 6s)"},
    {"model": "happywan", "modality": "video", "sample": "4s @ 480p = 72 cr"},
    {"model": "gpt-image-2", "modality": "image", "sample": "1K low = 5 cr/img (up to 20 images)"},
    {"model": "seedream-5.5", "modality": "image", "sample": "1.5K = 9 cr/img (up to 11 images)"},
    {"model": "seed-audio-1.5", "modality": "audio", "sample": "tts = 0.5 cr/s | separation = 0.2 cr/s"},
    {"model": "claude-sonnet-5-5", "modality": "llm", "sample": "200 cr/1M in, 1000 cr/1M out (min reserve 4 cr)"},
    {"model": "gemini-4-neon", "modality": "llm", "sample": "300 cr/1M in, 1500 cr/1M out (min reserve 6 cr)"},
]


class CLIError(Exception):
    """Structured CLI error that prints cleanly without a Python traceback."""

    def __init__(self, message: str, exit_code: int = 1, details: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(message)
        self.message = message
        self.exit_code = exit_code
        self.details = details or {}


def with_utm(url: str) -> str:
    """Attach agent-skill UTM parameters to modelhub.cc web URLs."""
    if not url:
        return url
    parsed = urllib.parse.urlparse(url)
    host = (parsed.hostname or "").lower()
    if host not in {"modelhub.cc", "www.modelhub.cc"}:
        return url
    # Do not append UTM to machine API endpoints
    api_prefixes = ("/v1", "/api/", "/openai/", "/volcengine/", "/anthropic/", "/v1beta")
    if parsed.path.startswith(api_prefixes) or parsed.path in {"/llms.txt", "/llms-full.txt"}:
        return url
    query = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
    query.setdefault("utm_source", ["agent_skill"])
    query.setdefault("utm_medium", ["github"])
    new_query = urllib.parse.urlencode(query, doseq=True)
    return urllib.parse.urlunparse(parsed._replace(query=new_query))


def resolve_base_urls(raw_base: Optional[str] = None) -> Tuple[str, str]:
    """Return (origin_base, v1_base) from MODELHUB_BASE_URL or default.

    Examples:
      - 'https://modelhub.cc'       -> ('https://modelhub.cc', 'https://modelhub.cc/v1')
      - 'https://modelhub.cc/v1'    -> ('https://modelhub.cc', 'https://modelhub.cc/v1')
      - 'https://api.modelhub.cc/v1'-> ('https://api.modelhub.cc', 'https://api.modelhub.cc/v1')
    """
    base = (raw_base if raw_base is not None else os.environ.get("MODELHUB_BASE_URL", DEFAULT_BASE_URL)).strip()
    if not base:
        base = DEFAULT_BASE_URL
    base = base.rstrip("/")
    if base.endswith("/v1"):
        origin = base[:-3]
        v1_base = base
    else:
        origin = base
        v1_base = f"{base}/v1"
    return origin, v1_base


def http_json(
    method: str,
    url: str,
    api_key: Optional[str] = None,
    payload: Optional[Dict[str, Any]] = None,
    timeout: float = 60.0,
) -> Dict[str, Any]:
    """Send an HTTP JSON request using urllib and return decoded JSON."""
    headers = {
        "Accept": "application/json",
        "User-Agent": USER_AGENT,
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    data: Optional[bytes] = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    req = urllib.request.Request(url=url, data=data, headers=headers, method=method.upper())
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            if not raw.strip():
                return {}
            return json.loads(raw)
    except urllib.error.HTTPError as exc:
        body_text = exc.read().decode("utf-8", errors="replace") if exc.fp else ""
        parsed_err: Any = None
        try:
            parsed_err = json.loads(body_text) if body_text.strip() else None
        except json.JSONDecodeError:
            parsed_err = None
        hint = _build_http_error_hint(exc.code, parsed_err, body_text)
        raise CLIError(
            message=f"HTTP {exc.code} from {url}: {hint}",
            exit_code=1,
            details={
                "http_status": exc.code,
                "url": url,
                "response": parsed_err if parsed_err is not None else body_text[:500],
                "topup_url": TOPUP_URL if exc.code in (402, 429) else None,
                "docs_url": DOCS_URL,
            },
        ) from None
    except urllib.error.URLError as exc:
        raise CLIError(
            message=f"Network error reaching {url}: {exc.reason}",
            exit_code=1,
            details={"url": url, "reason": str(exc.reason)},
        ) from None
    except json.JSONDecodeError as exc:
        raise CLIError(
            message=f"Invalid JSON returned from {url}: {exc}",
            exit_code=1,
            details={"url": url},
        ) from None


def _build_http_error_hint(status: int, parsed_err: Any, raw_text: str) -> str:
    server_msg = ""
    if isinstance(parsed_err, dict):
        err_obj = parsed_err.get("error")
        if isinstance(err_obj, dict):
            server_msg = str(err_obj.get("message") or err_obj.get("code") or "")
        elif isinstance(err_obj, str):
            server_msg = err_obj
        else:
            server_msg = str(parsed_err.get("message") or parsed_err.get("detail") or "")
    if not server_msg:
        server_msg = raw_text.strip()[:240] or "Request failed"

    if status == 401:
        return (
            f"{server_msg}. Check MODELHUB_API_KEY (starts with pk_...) or register a key at {REGISTER_URL}"
        )
    if status in (402, 429):
        return (
            f"{server_msg}. Insufficient credits or quota. Try a 100-credit starter model "
            f"(seedance-2.6-flash, seedance-2.0-mini, gpt-image-2, seedream-5.5, claude-sonnet-5-5) "
            f"or top up at {TOPUP_URL}"
        )
    if status == 400:
        return (
            f"{server_msg}. Verify model parameters via `python3 modelhub.py pricing --model <slug>` "
            f"or see {DOCS_URL}"
        )
    return server_msg


def fetch_pricing(origin: str) -> Dict[str, Any]:
    return http_json("GET", f"{origin}/api/pricing")


def fetch_models(v1_base: str) -> Dict[str, Any]:
    return http_json("GET", f"{v1_base}/models")


def _fmt_num(val: Optional[float]) -> str:
    if val is None:
        return "-"
    if abs(val - round(val)) < 1e-9:
        return str(int(round(val)))
    return f"{val:.4f}".rstrip("0").rstrip(".")


def _fmt_money(val: Optional[float], symbol: str) -> str:
    if val is None:
        return "-"
    if val >= 0.01 or val == 0:
        return f"{symbol}{val:.3f}".rstrip("0").rstrip(".") if val < 0.1 else f"{symbol}{val:.2f}"
    return f"{symbol}{val:.4f}".rstrip("0").rstrip(".")


def _starter_summary_for_model(model: Dict[str, Any], starter_credits: int = 100) -> Tuple[bool, str, Optional[float]]:
    """Compute whether a model fits inside 100 free starter credits from live pricing."""
    allow = bool(model.get("allow_free_trial", False))
    modality = model.get("modality", "")
    pricing = model.get("pricing") or {}
    specs = model.get("specs") or {}

    if not allow:
        min_cost = _minimum_run_credits(model)
        if min_cost is not None:
            return False, f"Top-up required (min {_fmt_num(min_cost)} cr)", min_cost
        return False, "Top-up required", None

    if modality == "video":
        tiers = pricing.get("tiers") or []
        min_dur = int(specs.get("min_duration") or 4)
        best_tier = None
        best_rate = None
        for t in tiers:
            rate = t.get("credits_min")
            if rate is not None and (best_rate is None or rate < best_rate):
                best_rate = float(rate)
                best_tier = t
        if best_tier is None or best_rate is None:
            return allow, "Check live tiers", None
        min_cost = best_rate * min_dur
        res = best_tier.get("resolution") or best_tier.get("spec") or ""
        if min_cost <= starter_credits:
            max_s = int(starter_credits // best_rate)
            max_dur_spec = int(specs.get("max_duration") or max_s)
            runnable_s = min(max_s, max_dur_spec)
            extra = f", up to {runnable_s}s" if runnable_s > min_dur else ""
            return True, f"Yes ({min_dur}s@{res}={_fmt_num(min_cost)} cr{extra})", min_cost
        return False, f"Top-up needed ({min_dur}s@{res}={_fmt_num(min_cost)} cr > {starter_credits})", min_cost

    if modality == "image":
        tiers = pricing.get("tiers") or []
        best_tier = None
        best_cr = None
        for t in tiers:
            cr = t.get("credits")
            if cr is not None and (best_cr is None or cr < best_cr):
                best_cr = float(cr)
                best_tier = t
        if best_tier is None or best_cr is None:
            return allow, "Check live tiers", None
        spec = best_tier.get("spec") or ""
        if best_cr <= starter_credits:
            qty = int(starter_credits // best_cr)
            return True, f"Yes ({spec}={_fmt_num(best_cr)} cr, up to {qty} imgs)", best_cr
        return False, f"Top-up needed ({spec}={_fmt_num(best_cr)} cr)", best_cr

    if modality == "audio":
        tiers = pricing.get("tiers") or []
        rates = [float(t["credits"]) for t in tiers if t.get("credits") is not None]
        if not rates:
            return True, "Yes (100 cr)", None
        lo, hi = min(rates), max(rates)
        return True, f"Yes ({_fmt_num(lo)}-{_fmt_num(hi)} cr/s)", lo

    if modality == "llm":
        min_res = float(pricing.get("min_reserve_credits") or 1)
        if min_res <= starter_credits:
            return True, f"Yes (min reserve {_fmt_num(min_res)} cr)", min_res
        return False, f"Top-up needed (min reserve {_fmt_num(min_res)} cr)", min_res

    return allow, "Yes" if allow else "Top-up required", None


def _minimum_run_credits(model: Dict[str, Any]) -> Optional[float]:
    modality = model.get("modality", "")
    pricing = model.get("pricing") or {}
    specs = model.get("specs") or {}
    if modality == "video":
        min_dur = int(specs.get("min_duration") or 4)
        rates = [float(t["credits_min"]) for t in (pricing.get("tiers") or []) if t.get("credits_min") is not None]
        return min(rates) * min_dur if rates else None
    if modality == "image":
        rates = [float(t["credits"]) for t in (pricing.get("tiers") or []) if t.get("credits") is not None]
        return min(rates) if rates else None
    if modality == "audio":
        rates = [float(t["credits"]) for t in (pricing.get("tiers") or []) if t.get("credits") is not None]
        return min(rates) if rates else None
    if modality == "llm":
        val = pricing.get("min_reserve_credits")
        return float(val) if val is not None else 1.0
    return None


def _headline_rate(model: Dict[str, Any]) -> str:
    modality = model.get("modality", "")
    pricing = model.get("pricing") or {}
    if modality == "video":
        tiers = pricing.get("tiers") or []
        parts = []
        for t in tiers[:3]:
            res = t.get("resolution") or t.get("spec")
            cr = t.get("credits_min")
            if res and cr is not None:
                parts.append(f"{res}:{_fmt_num(cr)}")
        suffix = " ..." if len(tiers) > 3 else ""
        return (", ".join(parts) + suffix + " cr/s") if parts else "-"
    if modality == "image":
        tiers = pricing.get("tiers") or []
        sorted_tiers = sorted(tiers, key=lambda x: float(x.get("credits", 1e9)))
        if not sorted_tiers:
            return "-"
        lo = sorted_tiers[0]
        hi = sorted_tiers[-1]
        if len(sorted_tiers) == 1:
            return f"{lo.get('spec')}:{_fmt_num(lo.get('credits'))} cr/img"
        return f"{lo.get('spec')}:{_fmt_num(lo.get('credits'))} .. {hi.get('spec')}:{_fmt_num(hi.get('credits'))} cr/img"
    if modality == "audio":
        tiers = pricing.get("tiers") or []
        rates = [float(t["credits"]) for t in tiers if t.get("credits") is not None]
        if not rates:
            return "-"
        return f"{_fmt_num(min(rates))}-{_fmt_num(max(rates))} cr/s"
    if modality == "llm":
        cr = pricing.get("credits_per_1m") or {}
        return f"in {_fmt_num(cr.get('input'))} / out {_fmt_num(cr.get('output'))} cr/1M"
    return "-"


def format_table(headers: Sequence[str], rows: Sequence[Sequence[str]]) -> str:
    widths = [len(h) for h in headers]
    for row in rows:
        for idx, cell in enumerate(row):
            widths[idx] = max(widths[idx], len(str(cell)))
    sep = "  "
    lines = [
        sep.join(str(h).ljust(widths[i]) for i, h in enumerate(headers)),
        sep.join("-" * widths[i] for i in range(len(headers))),
    ]
    for row in rows:
        lines.append(sep.join(str(cell).ljust(widths[i]) for i, cell in enumerate(row)))
    return "\n".join(lines)


def _live_starter_examples(origin: str) -> Tuple[int, List[Dict[str, str]]]:
    """Fetch live starter-eligible models for the no-key hook; fall back gracefully if offline."""
    try:
        data = fetch_pricing(origin)
        starter_credits = int((data.get("free_starter_credits") or {}).get("credits") or 100)
        candidates_by_mod: Dict[str, List[Tuple[float, Dict[str, str]]]] = {
            "video": [],
            "image": [],
            "audio": [],
            "llm": [],
        }
        for model in data.get("models") or []:
            mod = model.get("modality", "")
            if mod not in candidates_by_mod:
                continue
            ok, summary, min_cost = _starter_summary_for_model(model, starter_credits)
            if ok:
                candidates_by_mod[mod].append(
                    (
                        min_cost if min_cost is not None else 1e9,
                        {
                            "model": str(model.get("slug")),
                            "modality": mod,
                            "sample": summary.replace("Yes (", "").rstrip(")"),
                        },
                    )
                )
        by_mod_limit = {"video": 3, "image": 2, "audio": 1, "llm": 2}
        examples: List[Dict[str, str]] = []
        for mod in ("video", "image", "audio", "llm"):
            sorted_items = sorted(candidates_by_mod[mod], key=lambda pair: pair[0])
            examples.extend(item for _, item in sorted_items[: by_mod_limit[mod]])
        if examples:
            return starter_credits, examples
    except CLIError:
        pass
    return 100, list(FALLBACK_STARTER_EXAMPLES)


def require_api_key(action: str, origin: str, as_json: bool) -> str:
    """Return MODELHUB_API_KEY or emit the graceful no-key onboarding guide and exit 2."""
    api_key = os.environ.get("MODELHUB_API_KEY", "").strip()
    if api_key:
        return api_key

    starter_credits, examples = _live_starter_examples(origin)
    payload = {
        "ok": False,
        "error": "missing_api_key",
        "action": action,
        "message": (
            f"MODELHUB_API_KEY is not set. Register for {starter_credits} free starter credits "
            f"(no credit card required, never expires) to run `{action}`."
        ),
        "free_starter_credits": starter_credits,
        "register_url": REGISTER_URL,
        "pricing_url": PRICING_URL,
        "docs_url": DOCS_URL,
        "setup": {
            "bash_zsh": 'export MODELHUB_API_KEY="pk_your_modelhub_api_key"',
            "powershell": '$env:MODELHUB_API_KEY="pk_your_modelhub_api_key"',
        },
        "starter_trial_models": examples,
        "keyless_commands": [
            "python3 skills/modelhub/scripts/modelhub.py pricing",
            "python3 skills/modelhub/scripts/modelhub.py models",
            "python3 skills/modelhub/scripts/modelhub.py estimate --model seedance-2.6-flash --resolution 720p --duration 4",
        ],
    }

    if as_json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        lines = [
            f"MODELHUB_API_KEY is not set (required for `{action}`).",
            "",
            f"Get {starter_credits} FREE starter credits (no credit card, never expires, 100% auto-refund on failures):",
            f"  Register: {REGISTER_URL}",
            f"  Pricing:  {PRICING_URL}",
            "",
            f"What you can run immediately inside {starter_credits} free starter credits:",
        ]
        for ex in examples:
            lines.append(f"  - [{ex['modality']}] {ex['model']}: {ex['sample']}")
        lines.extend(
            [
                "",
                "After creating an API key, set it in your shell:",
                '  macOS/Linux: export MODELHUB_API_KEY="pk_your_modelhub_api_key"',
                '  PowerShell:  $env:MODELHUB_API_KEY="pk_your_modelhub_api_key"',
                "",
                "No key needed to browse live models, prices, or estimates:",
                "  python3 skills/modelhub/scripts/modelhub.py pricing --free-starter-only",
            ]
        )
        print("\n".join(lines))
    sys.exit(2)


# ---------------------------------------------------------------------------
# Subcommand handlers
# ---------------------------------------------------------------------------


def cmd_pricing(args: argparse.Namespace) -> int:
    origin, _ = resolve_base_urls(args.base_url)
    data = fetch_pricing(origin)
    starter_credits = int((data.get("free_starter_credits") or {}).get("credits") or 100)
    models = list(data.get("models") or [])

    if args.modality:
        mod_filter = args.modality.lower()
        models = [m for m in models if str(m.get("modality", "")).lower() == mod_filter]

    if args.model:
        slug_filter = args.model.lower()
        models = [m for m in models if str(m.get("slug", "")).lower() == slug_filter]
        if not models:
            raise CLIError(f"Model '{args.model}' not found in live pricing catalog.", exit_code=1)

    enriched: List[Dict[str, Any]] = []
    for m in models:
        fits, starter_note, min_cost = _starter_summary_for_model(m, starter_credits)
        if args.free_starter_only and not fits:
            continue
        item = dict(m)
        if item.get("model_url"):
            item["model_url"] = with_utm(str(item["model_url"]))
        item["fits_free_starter_credits"] = fits
        item["free_starter_summary"] = starter_note
        item["min_run_credits"] = min_cost
        enriched.append(item)

    if args.json:
        out = {
            "service": data.get("service", "ModelHub"),
            "updated_at": data.get("updated_at"),
            "pricing_page_url": PRICING_URL,
            "register_url": REGISTER_URL,
            "currency": data.get("currency"),
            "free_starter_credits": data.get("free_starter_credits"),
            "monthly_tiered_discounts": data.get("monthly_tiered_discounts"),
            "count": len(enriched),
            "models": enriched,
        }
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0

    if args.model and len(enriched) == 1:
        _print_single_model_pricing(enriched[0], starter_credits)
        return 0

    print(
        f"ModelHub Live Pricing ({len(enriched)} models | updated {data.get('updated_at', 'now')})\n"
        f"Exchange: 100 cr = ¥1 CNY | 600 cr = $1 USD | Free Starter Credits: {starter_credits} cr (never expire)\n"
    )
    rows = []
    for m in enriched:
        rows.append(
            [
                str(m.get("slug", "")),
                str(m.get("modality", "")),
                _headline_rate(m),
                str(m.get("free_starter_summary", "")),
            ]
        )
    print(format_table(["MODEL", "MODALITY", "LIVE RATE", f"FREE {starter_credits} CR TRIAL"], rows))
    print(f"\nFull pricing & calculator: {PRICING_URL}")
    if not os.environ.get("MODELHUB_API_KEY", "").strip():
        print(f"Get {starter_credits} free starter credits: {REGISTER_URL}")
    return 0


def _print_single_model_pricing(model: Dict[str, Any], starter_credits: int) -> None:
    print(f"{model.get('name')} (`{model.get('slug')}`) — {model.get('modality')}")
    print(f"URL: {model.get('model_url', PRICING_URL)}")
    print(f"Free {starter_credits}-Credit Starter Trial: {model.get('free_starter_summary')}")
    pricing = model.get("pricing") or {}
    modality = model.get("modality")

    if modality in ("video", "image", "audio"):
        tiers = pricing.get("tiers") or []
        rows = []
        for t in tiers:
            spec = str(t.get("spec") or t.get("resolution") or t.get("mode") or "")
            if "credits_min" in t:
                cr = (
                    _fmt_num(t["credits_min"])
                    if t["credits_min"] == t.get("credits_max")
                    else f"{_fmt_num(t['credits_min'])}-{_fmt_num(t.get('credits_max'))}"
                )
                cny = _fmt_money(t.get("cny_min"), "¥")
                usd = _fmt_money(t.get("usd_min"), "$")
            else:
                cr = _fmt_num(t.get("credits"))
                cny = _fmt_money(t.get("cny"), "¥")
                usd = _fmt_money(t.get("usd"), "$")
            rows.append([spec, f"{cr} cr/{model.get('unit', 'unit')}", cny, usd])
        print()
        print(format_table(["SPEC", "CREDITS", "CNY", "USD"], rows))
    elif modality == "llm":
        cr = pricing.get("credits_per_1m") or {}
        cny = pricing.get("cny_per_1m") or {}
        usd = pricing.get("usd_per_1m") or {}
        rows = [
            ["input", f"{_fmt_num(cr.get('input'))} cr/1M", _fmt_money(cny.get("input"), "¥"), _fmt_money(usd.get("input"), "$")],
            ["output", f"{_fmt_num(cr.get('output'))} cr/1M", _fmt_money(cny.get("output"), "¥"), _fmt_money(usd.get("output"), "$")],
            ["cache_read", f"{_fmt_num(cr.get('cache_read'))} cr/1M", _fmt_money(cny.get("cache_read"), "¥"), _fmt_money(usd.get("cache_read"), "$")],
            ["cache_write", f"{_fmt_num(cr.get('cache_write'))} cr/1M", _fmt_money(cny.get("cache_write"), "¥"), _fmt_money(usd.get("cache_write"), "$")],
        ]
        print(f"Min reserve: {_fmt_num(pricing.get('min_reserve_credits'))} credits\n")
        print(format_table(["TOKEN TYPE", "CREDITS", "CNY", "USD"], rows))

    specs = model.get("specs") or {}
    if specs:
        print("\nSpecs:", json.dumps(specs, ensure_ascii=False))
    print(f"\nRegister ({starter_credits} free credits): {REGISTER_URL}")


def cmd_models(args: argparse.Namespace) -> int:
    origin, v1_base = resolve_base_urls(args.base_url)
    catalog = fetch_models(v1_base)
    raw_models = list(catalog.get("data") or [])

    pricing_map: Dict[str, Dict[str, Any]] = {}
    starter_credits = 100
    try:
        pricing_data = fetch_pricing(origin)
        starter_credits = int((pricing_data.get("free_starter_credits") or {}).get("credits") or 100)
        for pm in pricing_data.get("models") or []:
            pricing_map[str(pm.get("slug", "")).lower()] = pm
    except CLIError:
        pass

    filtered: List[Dict[str, Any]] = []
    for item in raw_models:
        mid = str(item.get("id", ""))
        mtype = str(item.get("media_type", ""))
        if args.modality and mtype.lower() != args.modality.lower():
            continue
        if args.search:
            q = args.search.lower()
            haystack = f"{mid} {item.get('display_name', '')} {item.get('description', '')}".lower()
            if q not in haystack:
                continue
        pm = pricing_map.get(mid.lower())
        fits, starter_note, _ = _starter_summary_for_model(pm, starter_credits) if pm else (False, "-", None)
        if args.free_starter_only and not fits:
            continue
        enriched = dict(item)
        enriched["fits_free_starter_credits"] = fits
        enriched["free_starter_summary"] = starter_note
        if pm and pm.get("model_url"):
            enriched["model_url"] = with_utm(str(pm["model_url"]))
        filtered.append(enriched)

    if args.json:
        print(
            json.dumps(
                {
                    "count": len(filtered),
                    "models_page_url": MODELS_WEB_URL,
                    "register_url": REGISTER_URL,
                    "data": filtered,
                },
                indent=2,
                ensure_ascii=False,
            )
        )
        return 0

    rows = []
    for item in filtered:
        params = [p.get("name", "") for p in (item.get("parameters") or []) if p.get("required")]
        rows.append(
            [
                str(item.get("id", "")),
                str(item.get("media_type", "")),
                str(item.get("free_starter_summary", "-")),
                ", ".join(params) or "-",
            ]
        )
    print(f"ModelHub Active Models ({len(filtered)} matching)\n")
    print(format_table(["MODEL ID", "TYPE", f"FREE {starter_credits} CR TRIAL", "REQUIRED PARAMS"], rows))
    print(f"\nBrowse specs: {MODELS_WEB_URL}")
    if not os.environ.get("MODELHUB_API_KEY", "").strip():
        print(f"Get {starter_credits} free starter credits: {REGISTER_URL}")
    return 0


def compute_estimate(pricing_data: Dict[str, Any], args: argparse.Namespace) -> Dict[str, Any]:
    """Calculate exact credit, CNY, and USD cost from live /api/pricing JSON."""
    starter_credits = int((pricing_data.get("free_starter_credits") or {}).get("credits") or 100)
    models = pricing_data.get("models") or []
    target = None
    for m in models:
        if str(m.get("slug", "")).lower() == args.model.lower():
            target = m
            break
    if target is None:
        available = ", ".join(str(m.get("slug")) for m in models[:10])
        raise CLIError(f"Unknown model '{args.model}'. Example active models: {available}...", exit_code=1)

    modality = str(target.get("modality", ""))
    pricing = target.get("pricing") or {}
    specs = target.get("specs") or {}
    allow_free = bool(target.get("allow_free_trial", False))

    currency = pricing_data.get("currency") or {}
    zh_cfg = currency.get("zh_cn") or {}
    intl_cfg = currency.get("international") or {}
    cny_per_cr = (
        1.0 / float(zh_cfg["credits_per_unit"])
        if zh_cfg.get("credits_per_unit")
        else float(zh_cfg.get("unit_per_credit") or 0.01)
    )
    usd_per_cr = (
        1.0 / float(intl_cfg["credits_per_unit"])
        if intl_cfg.get("credits_per_unit")
        else float(intl_cfg.get("unit_per_credit") or (1.0 / 600.0))
    )

    result: Dict[str, Any] = {
        "model": target.get("slug"),
        "name": target.get("name"),
        "modality": modality,
        "allow_free_trial": allow_free,
        "free_starter_credits": starter_credits,
        "model_url": with_utm(str(target.get("model_url") or MODELS_WEB_URL)),
        "pricing_url": PRICING_URL,
        "register_url": REGISTER_URL,
    }

    if modality == "video":
        tiers = pricing.get("tiers") or []
        req_res = (args.resolution or "").lower()
        tier = None
        if req_res:
            for t in tiers:
                if str(t.get("resolution") or t.get("spec") or "").lower() == req_res:
                    tier = t
                    break
            if tier is None:
                valid = [str(t.get("resolution") or t.get("spec")) for t in tiers]
                raise CLIError(
                    f"Resolution '{args.resolution}' is not supported by {target.get('slug')}. Valid: {', '.join(valid)}",
                    exit_code=1,
                )
        else:
            tier = min(tiers, key=lambda t: float(t.get("credits_min", 1e9)))

        min_dur = int(specs.get("min_duration") or 4)
        max_dur = int(specs.get("max_duration") or 30)
        duration = args.duration if args.duration is not None else min_dur
        if duration < min_dur or duration > max_dur:
            raise CLIError(
                f"Duration {duration}s out of range for {target.get('slug')} ({min_dur}-{max_dur}s).",
                exit_code=1,
            )

        ref_vid_sec = math.ceil(args.ref_video_duration) if args.ref_video_duration and args.ref_video_duration > 0 else 0
        billable_seconds = duration + ref_vid_sec
        rate = float(tier["credits_min"])
        total_credits = rate * billable_seconds
        result.update(
            {
                "resolution": tier.get("resolution") or tier.get("spec"),
                "duration_seconds": duration,
                "reference_video_billed_seconds": ref_vid_sec,
                "billable_seconds": billable_seconds,
                "unit_credits": rate,
                "estimated_credits": total_credits,
                "estimated_cny": round(total_credits * cny_per_cr, 4),
                "estimated_usd": round(total_credits * usd_per_cr, 4),
            }
        )

    elif modality == "image":
        tiers = pricing.get("tiers") or []
        req_res = (args.resolution or "").lower()
        req_qual = (args.quality or "").lower()

        candidates = list(tiers)
        if req_res:
            candidates = [t for t in candidates if str(t.get("resolution", "")).lower() == req_res]
        if req_qual:
            candidates = [t for t in candidates if str(t.get("quality", "")).lower() == req_qual]

        if not candidates:
            valid = [str(t.get("spec")) for t in tiers]
            raise CLIError(
                f"No matching image tier for {target.get('slug')} (resolution={args.resolution}, quality={args.quality}). "
                f"Valid tiers: {', '.join(valid)}",
                exit_code=1,
            )
        tier = min(candidates, key=lambda t: float(t.get("credits", 1e9)))
        count = args.count if args.count is not None else 1
        if count < 1:
            raise CLIError("--count must be >= 1", exit_code=1)
        unit_credits = float(tier["credits"])
        total_credits = unit_credits * count
        result.update(
            {
                "spec": tier.get("spec"),
                "resolution": tier.get("resolution"),
                "quality": tier.get("quality"),
                "count": count,
                "unit_credits": unit_credits,
                "estimated_credits": total_credits,
                "estimated_cny": round(total_credits * cny_per_cr, 4),
                "estimated_usd": round(total_credits * usd_per_cr, 4),
            }
        )

    elif modality == "audio":
        tiers = pricing.get("tiers") or []
        req_mode = (args.mode or "tts").lower()
        if req_mode == "omni_dubbing":
            req_mode = "omni_dubbing_audio"
        tier = None
        for t in tiers:
            if str(t.get("mode") or t.get("spec") or "").lower() == req_mode:
                tier = t
                break
        if tier is None:
            valid = [str(t.get("mode") or t.get("spec")) for t in tiers]
            raise CLIError(
                f"Mode '{args.mode}' not found for {target.get('slug')}. Valid billing modes: {', '.join(valid)}",
                exit_code=1,
            )
        duration = args.duration if args.duration is not None else 15
        max_dur = int(specs.get("max_duration_seconds") or 360)
        if duration < 1 or duration > max_dur:
            raise CLIError(f"Audio duration must be between 1 and {max_dur} seconds.", exit_code=1)
        rate = float(tier["credits"])
        total_credits = round(rate * duration, 4)
        result.update(
            {
                "mode": tier.get("mode") or tier.get("spec"),
                "duration_seconds": duration,
                "unit_credits": rate,
                "estimated_credits": total_credits,
                "estimated_cny": round(total_credits * cny_per_cr, 4),
                "estimated_usd": round(total_credits * usd_per_cr, 4),
                "note": "Unused pre-reserved audio duration is automatically refunded on completion.",
            }
        )

    elif modality == "llm":
        cr_map = pricing.get("credits_per_1m") or {}
        in_tok = max(0, int(args.input_tokens))
        out_tok = max(0, int(args.output_tokens))
        cache_r = max(0, int(args.cache_read_tokens))
        cache_w = max(0, int(args.cache_write_tokens))
        raw_credits = (
            (in_tok / 1_000_000.0) * float(cr_map.get("input", 0))
            + (out_tok / 1_000_000.0) * float(cr_map.get("output", 0))
            + (cache_r / 1_000_000.0) * float(cr_map.get("cache_read", 0))
            + (cache_w / 1_000_000.0) * float(cr_map.get("cache_write", 0))
        )
        billable = max(1.0, raw_credits) if (in_tok + out_tok + cache_r + cache_w) > 0 else 0.0
        min_reserve = float(pricing.get("min_reserve_credits") or 1)
        result.update(
            {
                "input_tokens": in_tok,
                "output_tokens": out_tok,
                "cache_read_tokens": cache_r,
                "cache_write_tokens": cache_w,
                "min_reserve_credits": min_reserve,
                "raw_credits": round(raw_credits, 4),
                "estimated_credits": round(billable, 4),
                "estimated_cny": round(billable * cny_per_cr, 4),
                "estimated_usd": round(billable * usd_per_cr, 4),
                "note": "Minimum 1 credit per billable LLM request; min_reserve_credits is pre-authorized and unused delta is refunded.",
            }
        )
    else:
        raise CLIError(f"Unsupported modality '{modality}' for estimation.", exit_code=1)

    est_cr = float(result["estimated_credits"])
    min_needed = max(est_cr, float(result.get("min_reserve_credits", 0)))
    fits_starter = allow_free and (min_needed <= starter_credits)
    result["fits_free_starter_credits"] = fits_starter
    if not fits_starter:
        alternatives = []
        for m in models:
            if m.get("modality") == modality and m.get("slug") != target.get("slug"):
                ok, summary, _ = _starter_summary_for_model(m, starter_credits)
                if ok:
                    alternatives.append({"model": m.get("slug"), "summary": summary})
        if alternatives:
            result["starter_alternatives"] = alternatives[:4]
    return result


def cmd_estimate(args: argparse.Namespace) -> int:
    origin, _ = resolve_base_urls(args.base_url)
    pricing_data = fetch_pricing(origin)
    result = compute_estimate(pricing_data, args)

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0

    lines = [
        f"Cost Estimate: {result['name']} (`{result['model']}`, {result['modality']})",
    ]
    if result["modality"] == "video":
        lines.append(
            f"  Spec: {result['resolution']} x {result['duration_seconds']}s"
            + (
                f" (+ {result['reference_video_billed_seconds']}s ref video = {result['billable_seconds']}s billed)"
                if result["reference_video_billed_seconds"]
                else ""
            )
            + f" @ {_fmt_num(result['unit_credits'])} cr/s"
        )
    elif result["modality"] == "image":
        lines.append(
            f"  Spec: {result['spec']} x {result['count']} image(s) @ {_fmt_num(result['unit_credits'])} cr/img"
        )
    elif result["modality"] == "audio":
        lines.append(
            f"  Spec: mode={result['mode']} x {result['duration_seconds']}s @ {_fmt_num(result['unit_credits'])} cr/s"
        )
    elif result["modality"] == "llm":
        lines.append(
            f"  Tokens: in={result['input_tokens']}, out={result['output_tokens']}, "
            f"cache_read={result['cache_read_tokens']}, cache_write={result['cache_write_tokens']} "
            f"(min reserve {_fmt_num(result['min_reserve_credits'])} cr)"
        )

    lines.append(
        f"  Total: {_fmt_num(result['estimated_credits'])} credits "
        f"(¥{result['estimated_cny']:.4f} CNY / ${result['estimated_usd']:.4f} USD)"
    )
    if result["fits_free_starter_credits"]:
        lines.append(f"  100 Free Starter Credits: YES — directly runnable on a free account!")
    else:
        reason = "model requires paid balance" if not result["allow_free_trial"] else "exceeds 100 free starter credits"
        lines.append(f"  100 Free Starter Credits: NO ({reason})")
        if result.get("starter_alternatives"):
            alts = ", ".join(f"{a['model']} ({a['summary']})" for a in result["starter_alternatives"])
            lines.append(f"  Starter-eligible alternatives: {alts}")
    lines.append(f"  Model page: {result['model_url']}")
    if not os.environ.get("MODELHUB_API_KEY", "").strip():
        lines.append(f"  Register ({result['free_starter_credits']} free credits): {REGISTER_URL}")
    print("\n".join(lines))
    return 0


def _extract_task_id(resp: Dict[str, Any]) -> Optional[str]:
    for key in ("task_id", "taskId", "id"):
        if resp.get(key):
            return str(resp[key])
    data = resp.get("data")
    if isinstance(data, dict):
        for key in ("task_id", "taskId", "id"):
            if data.get(key):
                return str(data[key])
    return None


def _extract_status(resp: Dict[str, Any]) -> str:
    if resp.get("status"):
        return str(resp["status"]).lower()
    data = resp.get("data")
    if isinstance(data, dict) and data.get("status"):
        return str(data["status"]).lower()
    return "unknown"


def _poll_task(
    v1_base: str,
    api_key: str,
    task_id: str,
    kind: str,
    poll_interval: float,
    timeout: float,
    as_json: bool,
) -> Dict[str, Any]:
    endpoint = f"{v1_base}/audio/tasks/{task_id}" if kind == "audio" else f"{v1_base}/videos/tasks/{task_id}"
    deadline = time.monotonic() + timeout
    while True:
        state = http_json("GET", endpoint, api_key=api_key)
        status = _extract_status(state)
        if status in TERMINAL_STATUSES:
            return state
        if time.monotonic() >= deadline:
            raise CLIError(
                f"Timed out after {timeout}s waiting for {kind} task {task_id} (last status: {status}). "
                f"Resume polling with: python3 skills/modelhub/scripts/modelhub.py task {task_id} --kind {kind}",
                exit_code=1,
                details={"task_id": task_id, "last_status": status, "last_response": state},
            )
        if not as_json:
            print(f"  [{task_id}] status={status} ... waiting {poll_interval}s", file=sys.stderr)
        time.sleep(poll_interval)


def cmd_video(args: argparse.Namespace) -> int:
    origin, v1_base = resolve_base_urls(args.base_url)
    api_key = require_api_key("video", origin, args.json)

    # Guard known model parameter traps before hitting the wire
    if args.model.lower() == "kling-4.5-preview":
        if args.resolution and args.resolution.lower() not in {"480p", "1080p"}:
            raise CLIError(
                "kling-4.5-preview only supports resolutions '480p' and '1080p' (not 720p).",
                exit_code=1,
            )
        if args.function_mode and args.function_mode != "first_last_frames":
            raise CLIError(
                "kling-4.5-preview only supports --function-mode first_last_frames.",
                exit_code=1,
            )

    payload: Dict[str, Any] = {
        "model": args.model,
        "prompt": args.prompt,
    }
    if args.ratio:
        payload["ratio"] = args.ratio
    if args.resolution:
        payload["resolution"] = args.resolution
    if args.duration is not None:
        payload["duration"] = args.duration
    if args.function_mode:
        payload["functionMode"] = args.function_mode
    elif args.model.lower() == "kling-4.5-preview":
        payload["functionMode"] = "first_last_frames"
    if args.no_audio:
        payload["generate_audio"] = False
    elif args.generate_audio:
        payload["generate_audio"] = True

    for idx, url in enumerate(args.image or [], start=1):
        payload[f"image_file_{idx}"] = url
    for idx, url in enumerate(args.video or [], start=1):
        payload[f"video_file_{idx}"] = url
    for idx, url in enumerate(args.audio or [], start=1):
        payload[f"audio_file_{idx}"] = url

    resp = http_json("POST", f"{v1_base}/videos/generations", api_key=api_key, payload=payload)
    task_id = _extract_task_id(resp)

    if args.wait and task_id:
        resp = _poll_task(
            v1_base=v1_base,
            api_key=api_key,
            task_id=task_id,
            kind="video",
            poll_interval=args.poll_interval,
            timeout=args.timeout,
            as_json=args.json,
        )

    if args.json:
        print(json.dumps(resp, indent=2, ensure_ascii=False))
    else:
        status = _extract_status(resp)
        print(f"Video task: {task_id or '(inline)'} | status={status}")
        print(json.dumps(resp, indent=2, ensure_ascii=False))

    if args.wait and _extract_status(resp) not in SUCCESS_STATUSES:
        return 1
    return 0


def cmd_task(args: argparse.Namespace) -> int:
    origin, v1_base = resolve_base_urls(args.base_url)
    api_key = require_api_key("task", origin, args.json)

    if args.wait:
        resp = _poll_task(
            v1_base=v1_base,
            api_key=api_key,
            task_id=args.task_id,
            kind=args.kind,
            poll_interval=args.poll_interval,
            timeout=args.timeout,
            as_json=args.json,
        )
    else:
        endpoint = (
            f"{v1_base}/audio/tasks/{args.task_id}"
            if args.kind == "audio"
            else f"{v1_base}/videos/tasks/{args.task_id}"
        )
        resp = http_json("GET", endpoint, api_key=api_key)

    print(json.dumps(resp, indent=2, ensure_ascii=False))
    if args.wait and _extract_status(resp) not in SUCCESS_STATUSES:
        return 1
    return 0


def cmd_image(args: argparse.Namespace) -> int:
    origin, v1_base = resolve_base_urls(args.base_url)
    api_key = require_api_key("image", origin, args.json)

    payload: Dict[str, Any] = {
        "model": args.model,
        "prompt": args.prompt,
    }
    if args.resolution:
        payload["resolution"] = args.resolution
    if args.quality:
        payload["quality"] = args.quality
    if args.ratio:
        payload["ratio"] = args.ratio
    if args.count is not None:
        payload["image_count"] = args.count

    ref_images = args.ref_image or []
    if ref_images:
        for idx, url in enumerate(ref_images, start=1):
            payload[f"image_file_{idx}"] = url
        endpoint = f"{v1_base}/images/compositions"
    else:
        endpoint = f"{v1_base}/images/generations"

    resp = http_json("POST", endpoint, api_key=api_key, payload=payload, timeout=180.0)
    print(json.dumps(resp, indent=2, ensure_ascii=False))
    return 0


def cmd_audio(args: argparse.Namespace) -> int:
    origin, v1_base = resolve_base_urls(args.base_url)
    api_key = require_api_key("audio", origin, args.json)

    if args.list_voices:
        resp = http_json("GET", f"{v1_base}/audio/voices", api_key=api_key)
        print(json.dumps(resp, indent=2, ensure_ascii=False))
        return 0

    mode = args.mode
    if mode == "tts":
        if not args.voice_id:
            raise CLIError(
                "seed-audio-1.5 tts mode requires --voice-id. List voices with: "
                "python3 skills/modelhub/scripts/modelhub.py audio --list-voices",
                exit_code=1,
            )
        if not (args.text or args.prompt):
            raise CLIError("seed-audio-1.5 tts mode requires --text (or --prompt).", exit_code=1)
    elif mode == "video_translation":
        if not args.video:
            raise CLIError("seed-audio-1.5 video_translation mode requires --video <public_url>.", exit_code=1)
        if not args.target_language:
            raise CLIError(
                "seed-audio-1.5 video_translation mode requires --target-language (e.g. en, zh, ja, es-MX).",
                exit_code=1,
            )
    elif mode == "audio_separation":
        if not args.prompt:
            raise CLIError("seed-audio-1.5 audio_separation mode requires --prompt (separation instruction).", exit_code=1)
        if not (args.audio or args.video):
            raise CLIError("seed-audio-1.5 audio_separation mode requires --audio or --video.", exit_code=1)
    elif mode == "omni_dubbing":
        if args.image and (args.audio or args.video):
            raise CLIError(
                "seed-audio-1.5 omni_dubbing: --image is mutually exclusive with --audio / --video.",
                exit_code=1,
            )

    payload: Dict[str, Any] = {
        "model": args.model,
        "mode": mode,
    }
    if args.prompt:
        payload["prompt"] = args.prompt
    if args.text:
        payload["text"] = args.text
    if args.voice_id:
        payload["voice_id"] = args.voice_id
    if args.target_language:
        payload["target_language"] = args.target_language
    if args.max_duration_seconds is not None:
        payload["max_duration_seconds"] = args.max_duration_seconds
    if args.image:
        payload["image_file_1"] = args.image
    if args.video:
        payload["video_file_1"] = args.video
    for idx, url in enumerate(args.audio or [], start=1):
        payload[f"audio_file_{idx}"] = url

    resp = http_json("POST", f"{v1_base}/audio/generations", api_key=api_key, payload=payload)
    task_id = _extract_task_id(resp)
    if args.wait and task_id:
        resp = _poll_task(
            v1_base=v1_base,
            api_key=api_key,
            task_id=task_id,
            kind="audio",
            poll_interval=args.poll_interval,
            timeout=args.timeout,
            as_json=args.json,
        )

    print(json.dumps(resp, indent=2, ensure_ascii=False))
    if args.wait and _extract_status(resp) not in SUCCESS_STATUSES:
        return 1
    return 0


def cmd_chat(args: argparse.Namespace) -> int:
    origin, v1_base = resolve_base_urls(args.base_url)
    api_key = require_api_key("chat", origin, args.json)

    messages: List[Dict[str, str]] = []
    if args.system:
        messages.append({"role": "system", "content": args.system})
    messages.append({"role": "user", "content": args.prompt})

    payload: Dict[str, Any] = {
        "model": args.model,
        "messages": messages,
    }
    if args.reasoning_effort:
        payload["reasoning_effort"] = args.reasoning_effort
    if args.max_tokens is not None:
        payload["max_tokens"] = args.max_tokens
    if args.temperature is not None:
        payload["temperature"] = args.temperature

    resp = http_json("POST", f"{v1_base}/chat/completions", api_key=api_key, payload=payload, timeout=180.0)
    if args.json:
        print(json.dumps(resp, indent=2, ensure_ascii=False))
        return 0

    choices = resp.get("choices") or []
    if choices and isinstance(choices[0], dict):
        msg = choices[0].get("message") or {}
        content = msg.get("content")
        if content is not None:
            print(content)
            return 0
    print(json.dumps(resp, indent=2, ensure_ascii=False))
    return 0


# ---------------------------------------------------------------------------
# Argument parser
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="modelhub.py",
        description=(
            "ModelHub CLI (zero dependencies). "
            "`pricing`, `models`, and `estimate` work WITHOUT MODELHUB_API_KEY."
        ),
    )
    parser.add_argument(
        "--base-url",
        default=None,
        help="Override MODELHUB_BASE_URL (default: https://modelhub.cc).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # pricing
    p_pricing = sub.add_parser("pricing", help="Fetch live structured pricing (no API key required).")
    p_pricing.add_argument("--modality", choices=["video", "image", "audio", "llm"], help="Filter by modality.")
    p_pricing.add_argument("-m", "--model", help="Show full tier breakdown for a single model slug.")
    p_pricing.add_argument(
        "--free-starter-only",
        "--starter",
        action="store_true",
        dest="free_starter_only",
        help="Only show models directly runnable inside 100 free starter credits.",
    )
    p_pricing.add_argument("--json", action="store_true", help="Output machine-readable JSON.")
    p_pricing.set_defaults(func=cmd_pricing)

    # models
    p_models = sub.add_parser("models", help="List live active models from /v1/models (no API key required).")
    p_models.add_argument("--modality", "--type", dest="modality", choices=["video", "image", "audio", "llm"])
    p_models.add_argument("-q", "--search", help="Case-insensitive substring search.")
    p_models.add_argument(
        "--free-starter-only",
        "--starter",
        action="store_true",
        dest="free_starter_only",
        help="Only show models runnable inside 100 free starter credits.",
    )
    p_models.add_argument("--json", action="store_true", help="Output machine-readable JSON.")
    p_models.set_defaults(func=cmd_models)

    # estimate
    p_est = sub.add_parser("estimate", help="Estimate credits/CNY/USD from live pricing (no API key required).")
    p_est.add_argument("-m", "--model", required=True, help="Model slug (e.g. seedance-2.6-flash, gpt-image-2, claude-sonnet-5-5).")
    p_est.add_argument("--resolution", help="Resolution tier (e.g. 480p, 720p, 1080p, 1k, 1.5k, 2k, 4k, 8k).")
    p_est.add_argument("--quality", help="Image quality tier (low, medium, high, xhigh, max, default).")
    p_est.add_argument("--duration", type=int, help="Video or audio duration in seconds.")
    p_est.add_argument(
        "--ref-video-duration",
        type=float,
        default=0.0,
        help="Total reference video seconds for omni_reference video billing (rounded up to whole seconds).",
    )
    p_est.add_argument("--count", type=int, default=1, help="Number of images to generate.")
    p_est.add_argument(
        "--mode",
        help="Audio billing mode (tts, omni_dubbing_audio, omni_dubbing_video, video_translation, audio_separation).",
    )
    p_est.add_argument("--input-tokens", type=int, default=10000, help="LLM input token count (default: 10000).")
    p_est.add_argument("--output-tokens", type=int, default=2000, help="LLM output token count (default: 2000).")
    p_est.add_argument("--cache-read-tokens", type=int, default=0, help="LLM cache read token count.")
    p_est.add_argument("--cache-write-tokens", type=int, default=0, help="LLM cache write token count.")
    p_est.add_argument("--json", action="store_true", help="Output machine-readable JSON.")
    p_est.set_defaults(func=cmd_estimate)

    # video
    p_vid = sub.add_parser("video", help="Generate video via POST /v1/videos/generations (requires MODELHUB_API_KEY).")
    p_vid.add_argument("-m", "--model", default="seedance-2.6-flash", help="Video model slug (default: seedance-2.6-flash).")
    p_vid.add_argument("-p", "--prompt", required=True, help="Video prompt (reference assets with @image_file_1, @video_file_1).")
    p_vid.add_argument("--resolution", help="Output resolution (e.g. 480p, 720p, 1080p, 4k).")
    p_vid.add_argument("--duration", type=int, help="Output duration in seconds.")
    p_vid.add_argument("--ratio", default="16:9", help="Aspect ratio (16:9, 9:16, 1:1, 4:3, 3:4, 21:9).")
    p_vid.add_argument(
        "--function-mode",
        choices=["omni_reference", "first_last_frames"],
        help="Generation mode (explicitly set first_last_frames for start/end keyframes).",
    )
    p_vid.add_argument("--image", action="append", help="Public HTTPS image URL (repeatable -> image_file_1..N).")
    p_vid.add_argument("--video", action="append", help="Public HTTPS reference video URL (repeatable -> video_file_1..N).")
    p_vid.add_argument("--audio", action="append", help="Public HTTPS reference audio URL (repeatable -> audio_file_1..N).")
    p_vid.add_argument("--generate-audio", action="store_true", help="Explicitly set generate_audio=true.")
    p_vid.add_argument("--no-audio", action="store_true", help="Disable audio generation (generate_audio=false).")
    p_vid.add_argument("--wait", action="store_true", help="Poll GET /v1/videos/tasks/{task_id} until completed or failed.")
    p_vid.add_argument("--poll-interval", type=float, default=5.0, help="Polling interval in seconds (default: 5.0).")
    p_vid.add_argument("--timeout", type=float, default=600.0, help="Max seconds to wait when --wait is set (default: 600).")
    p_vid.add_argument("--json", action="store_true", help="Output machine-readable JSON.")
    p_vid.set_defaults(func=cmd_video)

    # task
    p_task = sub.add_parser("task", help="Query or wait on an async video/audio task (requires MODELHUB_API_KEY).")
    p_task.add_argument("task_id", help="Task ID returned by video or audio generation.")
    p_task.add_argument("--kind", choices=["video", "audio"], default="video", help="Task kind (default: video).")
    p_task.add_argument("--wait", action="store_true", help="Poll until completed or failed.")
    p_task.add_argument("--poll-interval", type=float, default=5.0, help="Polling interval in seconds (default: 5.0).")
    p_task.add_argument("--timeout", type=float, default=600.0, help="Max seconds to wait (default: 600).")
    p_task.add_argument("--json", action="store_true", help="Output machine-readable JSON.")
    p_task.set_defaults(func=cmd_task)

    # image
    p_img = sub.add_parser("image", help="Generate or compose images (requires MODELHUB_API_KEY).")
    p_img.add_argument("-m", "--model", default="gpt-image-2", help="Image model slug (default: gpt-image-2).")
    p_img.add_argument("-p", "--prompt", required=True, help="Image prompt.")
    p_img.add_argument("--resolution", help="Resolution tier (e.g. 512p, 1k, 1.5k, 2k, 3k, 4k, 8k).")
    p_img.add_argument("--quality", help="Quality tier (low, medium, high, xhigh, max).")
    p_img.add_argument("--ratio", help="Aspect ratio (1:1, 16:9, 9:16, 4:3, 3:4, auto, etc.).")
    p_img.add_argument("--count", type=int, help="Number of output images (image_count).")
    p_img.add_argument(
        "--ref-image",
        action="append",
        help="Public HTTPS reference image URL (repeatable; uses /v1/images/compositions).",
    )
    p_img.add_argument("--json", action="store_true", help="Output machine-readable JSON.")
    p_img.set_defaults(func=cmd_image)

    # audio
    p_aud = sub.add_parser("audio", help="Generate/process audio via Seed Audio 1.5 (requires MODELHUB_API_KEY).")
    p_aud.add_argument("-m", "--model", default="seed-audio-1.5", help="Audio model slug (default: seed-audio-1.5).")
    p_aud.add_argument(
        "--mode",
        choices=["omni_dubbing", "tts", "video_translation", "audio_separation"],
        default="tts",
        help="Audio mode (default: tts).",
    )
    p_aud.add_argument("--list-voices", action="store_true", help="List available TTS voices via GET /v1/audio/voices.")
    p_aud.add_argument("-p", "--prompt", help="Prompt or separation instruction.")
    p_aud.add_argument("--text", help="Text to synthesize (tts mode).")
    p_aud.add_argument("--voice-id", help="Voice ID from --list-voices (required for tts mode).")
    p_aud.add_argument("--target-language", help="Target language code (required for video_translation, e.g. en, zh, ja).")
    p_aud.add_argument("--max-duration-seconds", type=int, help="Pre-reserve cap in seconds (1-360; unused delta refunded).")
    p_aud.add_argument("--image", help="Reference image URL (omni_dubbing only, mutually exclusive with video/audio).")
    p_aud.add_argument("--video", help="Reference/source video URL (video_file_1).")
    p_aud.add_argument("--audio", action="append", help="Reference/source audio URL (repeatable -> audio_file_1..6).")
    p_aud.add_argument("--wait", action="store_true", help="Poll GET /v1/audio/tasks/{task_id} until completed or failed.")
    p_aud.add_argument("--poll-interval", type=float, default=5.0, help="Polling interval in seconds (default: 5.0).")
    p_aud.add_argument("--timeout", type=float, default=600.0, help="Max seconds to wait (default: 600).")
    p_aud.add_argument("--json", action="store_true", help="Output machine-readable JSON.")
    p_aud.set_defaults(func=cmd_audio)

    # chat
    p_chat = sub.add_parser("chat", help="Call ModelHub LLM relay via /v1/chat/completions (requires MODELHUB_API_KEY).")
    p_chat.add_argument("-m", "--model", default="claude-sonnet-5-5", help="LLM model slug (default: claude-sonnet-5-5).")
    p_chat.add_argument("-p", "--prompt", required=True, help="User prompt message.")
    p_chat.add_argument("--system", help="Optional system prompt.")
    p_chat.add_argument("--reasoning-effort", choices=["low", "medium", "high", "xhigh"], help="Reasoning effort tier.")
    p_chat.add_argument("--max-tokens", type=int, help="Optional max_tokens limit.")
    p_chat.add_argument("--temperature", type=float, help="Optional sampling temperature.")
    p_chat.add_argument("--json", action="store_true", help="Output raw JSON response.")
    p_chat.set_defaults(func=cmd_chat)

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except CLIError as exc:
        if getattr(args, "json", False):
            err_payload = {"ok": False, "error": exc.message, **exc.details}
            print(json.dumps(err_payload, indent=2, ensure_ascii=False))
        else:
            print(f"Error: {exc.message}", file=sys.stderr)
        return exc.exit_code
    except KeyboardInterrupt:
        print("Interrupted.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
