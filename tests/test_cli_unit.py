"""Unit tests for skills/modelhub/scripts/modelhub.py (zero network required)."""

from __future__ import annotations

import contextlib
import io
import json
import os
import pathlib
import sys
import unittest
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "skills" / "modelhub" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import modelhub  # noqa: E402


SAMPLE_PRICING = {
    "schema_version": "1.0",
    "service": "ModelHub",
    "updated_at": "2026-12-27T00:00:00Z",
    "pricing_page_url": "https://modelhub.cc/pricing",
    "currency": {
        "zh_cn": {"currency": "CNY", "symbol": "¥", "credits_per_unit": 100, "unit_per_credit": 0.01},
        "international": {"currency": "USD", "symbol": "$", "credits_per_unit": 600, "unit_per_credit": 0.001667},
    },
    "free_starter_credits": {"credits": 100, "never_expires": True},
    "monthly_tiered_discounts": {"tiers": []},
    "models": [
        {
            "slug": "seedance-2.6",
            "name": "Seedance 2.6",
            "modality": "video",
            "unit": "second",
            "model_url": "https://modelhub.cc/models/seedance-2.6",
            "allow_free_trial": False,
            "pricing": {
                "kind": "per_second",
                "tiers": [
                    {"spec": "720p", "resolution": "720p", "credits_min": 39, "credits_max": 39, "cny_min": 0.39, "usd_min": 0.065},
                ],
            },
            "specs": {"resolutions": ["720p"], "min_duration": 4, "max_duration": 30},
        },
        {
            "slug": "seedance-2.6-flash",
            "name": "Seedance 2.6 Flash",
            "modality": "video",
            "unit": "second",
            "model_url": "https://modelhub.cc/models/seedance-2.6-flash",
            "allow_free_trial": True,
            "pricing": {
                "kind": "per_second",
                "tiers": [
                    {"spec": "480p", "resolution": "480p", "credits_min": 12, "credits_max": 12, "cny_min": 0.12, "usd_min": 0.02},
                    {"spec": "720p", "resolution": "720p", "credits_min": 18, "credits_max": 18, "cny_min": 0.18, "usd_min": 0.03},
                ],
            },
            "specs": {"resolutions": ["480p", "720p"], "min_duration": 4, "max_duration": 30},
        },
        {
            "slug": "gpt-image-2",
            "name": "GPT Image 2",
            "modality": "image",
            "unit": "image",
            "model_url": "https://modelhub.cc/models/gpt-image-2",
            "allow_free_trial": True,
            "pricing": {
                "kind": "per_image",
                "tiers": [
                    {"spec": "1k/low", "resolution": "1k", "quality": "low", "credits": 5, "cny": 0.05, "usd": 0.008333},
                    {"spec": "1k/medium", "resolution": "1k", "quality": "medium", "credits": 9, "cny": 0.09, "usd": 0.015},
                ],
            },
            "specs": {"resolutions": ["1k"], "qualities": ["low", "medium"]},
        },
        {
            "slug": "seed-audio-1.5",
            "name": "Seed Audio 1.5",
            "modality": "audio",
            "unit": "second",
            "model_url": "https://modelhub.cc/models/seed-audio-1.5",
            "allow_free_trial": True,
            "pricing": {
                "kind": "per_second_by_mode",
                "tiers": [
                    {"spec": "tts", "mode": "tts", "credits": 0.5, "cny": 0.005, "usd": 0.000833},
                    {"spec": "audio_separation", "mode": "audio_separation", "credits": 0.2, "cny": 0.002, "usd": 0.000333},
                    {"spec": "video_translation", "mode": "video_translation", "credits": 2.0, "cny": 0.02, "usd": 0.003333},
                ],
            },
            "specs": {"modes": ["omni_dubbing", "tts", "video_translation", "audio_separation"], "max_duration_seconds": 360},
        },
        {
            "slug": "claude-sonnet-5-5",
            "name": "Claude Sonnet 5.5",
            "modality": "llm",
            "unit": "1m_tokens",
            "model_url": "https://modelhub.cc/models/claude-sonnet-5-5",
            "allow_free_trial": True,
            "pricing": {
                "kind": "per_million_tokens",
                "credits_per_1m": {"input": 200, "output": 1000, "cache_read": 10, "cache_write": 250},
                "cny_per_1m": {"input": 2, "output": 10, "cache_read": 0.1, "cache_write": 2.5},
                "usd_per_1m": {"input": 0.333333, "output": 1.666667, "cache_read": 0.016667, "cache_write": 0.416667},
                "min_reserve_credits": 4,
            },
            "specs": {"context_window": 200000},
        },
    ],
}

SAMPLE_MODELS = {
    "data": [
        {
            "id": "seedance-2.6-flash",
            "media_type": "video",
            "display_name": "Seedance 2.6 Flash",
            "description": "Fast video model",
            "parameters": [
                {"name": "model", "required": True},
                {"name": "prompt", "required": True},
            ],
        },
        {
            "id": "seedance-2.6",
            "media_type": "video",
            "display_name": "Seedance 2.6",
            "description": "Flagship video model",
            "parameters": [
                {"name": "model", "required": True},
                {"name": "prompt", "required": True},
            ],
        },
    ]
}


def run_cli(argv: list[str], env: dict[str, str] | None = None) -> tuple[int, str, str]:
    stdout_buf = io.StringIO()
    stderr_buf = io.StringIO()
    clean_env = dict(os.environ)
    clean_env.pop("MODELHUB_API_KEY", None)
    clean_env.pop("MODELHUB_BASE_URL", None)
    if env:
        clean_env.update(env)
    with mock.patch.dict(os.environ, clean_env, clear=True):
        with contextlib.redirect_stdout(stdout_buf), contextlib.redirect_stderr(stderr_buf):
            try:
                rc = modelhub.main(argv)
            except SystemExit as exc:
                rc = int(exc.code) if isinstance(exc.code, int) else 1
    return rc, stdout_buf.getvalue(), stderr_buf.getvalue()


class TestURLHelpers(unittest.TestCase):
    def test_resolve_base_urls(self) -> None:
        self.assertEqual(
            modelhub.resolve_base_urls("https://modelhub.cc"),
            ("https://modelhub.cc", "https://modelhub.cc/v1"),
        )
        self.assertEqual(
            modelhub.resolve_base_urls("https://modelhub.cc/v1/"),
            ("https://modelhub.cc", "https://modelhub.cc/v1"),
        )
        self.assertEqual(
            modelhub.resolve_base_urls("https://api.modelhub.cc/v1"),
            ("https://api.modelhub.cc", "https://api.modelhub.cc/v1"),
        )

    def test_with_utm_web_vs_api(self) -> None:
        self.assertEqual(
            modelhub.with_utm("https://modelhub.cc/models/seedance-2.6"),
            "https://modelhub.cc/models/seedance-2.6?utm_source=agent_skill&utm_medium=github",
        )
        self.assertEqual(
            modelhub.with_utm("https://modelhub.cc/api/pricing"),
            "https://modelhub.cc/api/pricing",
        )
        self.assertEqual(
            modelhub.with_utm("https://modelhub.cc/v1/models"),
            "https://modelhub.cc/v1/models",
        )


class TestNoKeyHooks(unittest.TestCase):
    @mock.patch.object(modelhub, "fetch_pricing", return_value=SAMPLE_PRICING)
    def test_generation_commands_gracefully_prompt_without_api_key(self, _mock_pricing: mock.MagicMock) -> None:
        cases = [
            ["video", "--prompt", "test clip"],
            ["image", "--prompt", "test image"],
            ["chat", "--prompt", "hello"],
            ["audio", "--mode", "tts", "--voice-id", "v1", "--text", "hi"],
            ["task", "vid_123"],
        ]
        for argv in cases:
            with self.subTest(argv=argv):
                rc, out, err = run_cli(argv)
                self.assertEqual(rc, 2)
                self.assertEqual(err, "")
                self.assertNotIn("Traceback", out)
                self.assertIn("100 FREE starter credits", out)
                self.assertIn("https://modelhub.cc/register?utm_source=agent_skill&utm_medium=github", out)
                self.assertIn("export MODELHUB_API_KEY=", out)

    @mock.patch.object(modelhub, "fetch_pricing", return_value=SAMPLE_PRICING)
    def test_no_key_json_mode(self, _mock_pricing: mock.MagicMock) -> None:
        rc, out, err = run_cli(["video", "--prompt", "test", "--json"])
        self.assertEqual(rc, 2)
        self.assertEqual(err, "")
        payload = json.loads(out)
        self.assertFalse(payload["ok"])
        self.assertEqual(payload["error"], "missing_api_key")
        self.assertEqual(payload["free_starter_credits"], 100)
        self.assertIn("utm_source=agent_skill", payload["register_url"])
        self.assertTrue(payload["starter_trial_models"])


class TestKeylessCommands(unittest.TestCase):
    @mock.patch.object(modelhub, "fetch_pricing", return_value=SAMPLE_PRICING)
    def test_pricing_free_starter_filter_and_json(self, _mock_pricing: mock.MagicMock) -> None:
        rc, out, _ = run_cli(["pricing", "--free-starter-only", "--json"])
        self.assertEqual(rc, 0)
        data = json.loads(out)
        slugs = [m["slug"] for m in data["models"]]
        self.assertIn("seedance-2.6-flash", slugs)
        self.assertIn("gpt-image-2", slugs)
        self.assertNotIn("seedance-2.6", slugs)
        for m in data["models"]:
            self.assertIn("utm_source=agent_skill", m["model_url"])

    @mock.patch.object(modelhub, "fetch_pricing", return_value=SAMPLE_PRICING)
    @mock.patch.object(modelhub, "fetch_models", return_value=SAMPLE_MODELS)
    def test_models_search_and_starter_filter(self, _mock_models: mock.MagicMock, _mock_pricing: mock.MagicMock) -> None:
        rc, out, _ = run_cli(["models", "--modality", "video", "--free-starter-only", "--json"])
        self.assertEqual(rc, 0)
        data = json.loads(out)
        self.assertEqual([m["id"] for m in data["data"]], ["seedance-2.6-flash"])

    @mock.patch.object(modelhub, "fetch_pricing", return_value=SAMPLE_PRICING)
    def test_estimate_video_with_reference_video_rounding(self, _mock_pricing: mock.MagicMock) -> None:
        rc, out, _ = run_cli(
            [
                "estimate",
                "--model",
                "seedance-2.6-flash",
                "--resolution",
                "720p",
                "--duration",
                "4",
                "--ref-video-duration",
                "2.2",
                "--json",
            ]
        )
        self.assertEqual(rc, 0)
        est = json.loads(out)
        # 4s output + ceil(2.2) = 3s ref -> 7s * 18 cr/s = 126 cr (> 100 starter)
        self.assertEqual(est["reference_video_billed_seconds"], 3)
        self.assertEqual(est["billable_seconds"], 7)
        self.assertEqual(est["estimated_credits"], 126.0)
        self.assertFalse(est["fits_free_starter_credits"])

    @mock.patch.object(modelhub, "fetch_pricing", return_value=SAMPLE_PRICING)
    def test_estimate_image_audio_and_llm(self, _mock_pricing: mock.MagicMock) -> None:
        rc1, out1, _ = run_cli(["estimate", "-m", "gpt-image-2", "--resolution", "1k", "--quality", "low", "--count", "4", "--json"])
        self.assertEqual(rc1, 0)
        est1 = json.loads(out1)
        self.assertEqual(est1["estimated_credits"], 20.0)
        self.assertTrue(est1["fits_free_starter_credits"])

        rc2, out2, _ = run_cli(["estimate", "-m", "seed-audio-1.5", "--mode", "tts", "--duration", "20", "--json"])
        self.assertEqual(rc2, 0)
        est2 = json.loads(out2)
        self.assertEqual(est2["estimated_credits"], 10.0)
        self.assertTrue(est2["fits_free_starter_credits"])

        rc3, out3, _ = run_cli(
            ["estimate", "-m", "claude-sonnet-5-5", "--input-tokens", "50000", "--output-tokens", "5000", "--json"]
        )
        self.assertEqual(rc3, 0)
        est3 = json.loads(out3)
        # 0.05 * 200 + 0.005 * 1000 = 15 credits
        self.assertEqual(est3["estimated_credits"], 15.0)
        self.assertTrue(est3["fits_free_starter_credits"])


class TestAuthenticatedCommands(unittest.TestCase):
    @mock.patch("time.sleep", return_value=None)
    @mock.patch.object(modelhub, "http_json")
    def test_video_submit_and_wait_polling(self, mock_http: mock.MagicMock, _mock_sleep: mock.MagicMock) -> None:
        mock_http.side_effect = [
            {"task_id": "vid_001", "status": "queued"},
            {"task_id": "vid_001", "status": "in_progress"},
            {"task_id": "vid_001", "status": "completed", "video_url": "https://cdn.example/out.mp4"},
        ]
        rc, out, _ = run_cli(
            [
                "video",
                "--model",
                "seedance-2.0-mini",
                "--prompt",
                "Transition from start to end",
                "--function-mode",
                "first_last_frames",
                "--image",
                "https://example.com/1.png",
                "--image",
                "https://example.com/2.png",
                "--resolution",
                "720p",
                "--duration",
                "4",
                "--wait",
                "--poll-interval",
                "0.1",
                "--json",
            ],
            env={"MODELHUB_API_KEY": "pk_test_key", "MODELHUB_BASE_URL": "https://custom.example/v1"},
        )
        self.assertEqual(rc, 0)
        result = json.loads(out)
        self.assertEqual(result["status"], "completed")
        post_call = mock_http.call_args_list[0]
        self.assertEqual(post_call.args[0], "POST")
        self.assertEqual(post_call.args[1], "https://custom.example/v1/videos/generations")
        self.assertEqual(post_call.kwargs["payload"]["image_file_1"], "https://example.com/1.png")
        self.assertEqual(post_call.kwargs["payload"]["image_file_2"], "https://example.com/2.png")
        self.assertEqual(post_call.kwargs["payload"]["functionMode"], "first_last_frames")

    def test_kling_parameter_guard(self) -> None:
        rc, _, err = run_cli(
            ["video", "--model", "kling-4.5-preview", "--prompt", "test", "--resolution", "720p"],
            env={"MODELHUB_API_KEY": "pk_test_key"},
        )
        self.assertEqual(rc, 1)
        self.assertIn("480p", err)

    @mock.patch.object(modelhub, "http_json", return_value={"data": [{"url": "https://cdn.example/img.png"}]})
    def test_image_compositions_routing(self, mock_http: mock.MagicMock) -> None:
        rc, _, _ = run_cli(
            [
                "image",
                "--model",
                "seedream-5.5",
                "--prompt",
                "Combine objects",
                "--ref-image",
                "https://example.com/a.png",
                "--json",
            ],
            env={"MODELHUB_API_KEY": "pk_test_key"},
        )
        self.assertEqual(rc, 0)
        self.assertEqual(mock_http.call_args.args[1], "https://modelhub.cc/v1/images/compositions")
        self.assertEqual(mock_http.call_args.kwargs["payload"]["image_file_1"], "https://example.com/a.png")

    def test_audio_mode_validation(self) -> None:
        rc, _, err = run_cli(
            ["audio", "--mode", "tts", "--text", "Missing voice id"],
            env={"MODELHUB_API_KEY": "pk_test_key"},
        )
        self.assertEqual(rc, 1)
        self.assertIn("--voice-id", err)

        rc2, _, err2 = run_cli(
            ["audio", "--mode", "video_translation", "--video", "https://example.com/v.mp4"],
            env={"MODELHUB_API_KEY": "pk_test_key"},
        )
        self.assertEqual(rc2, 1)
        self.assertIn("--target-language", err2)

    @mock.patch.object(
        modelhub,
        "http_json",
        return_value={"choices": [{"message": {"role": "assistant", "content": "Hello from ModelHub!"}}]},
    )
    def test_chat_command(self, mock_http: mock.MagicMock) -> None:
        rc, out, _ = run_cli(
            ["chat", "--model", "gemini-4-neon", "--reasoning-effort", "medium", "--prompt", "Hi"],
            env={"MODELHUB_API_KEY": "pk_test_key"},
        )
        self.assertEqual(rc, 0)
        self.assertEqual(out.strip(), "Hello from ModelHub!")
        self.assertEqual(mock_http.call_args.kwargs["payload"]["reasoning_effort"], "medium")


if __name__ == "__main__":
    unittest.main()
