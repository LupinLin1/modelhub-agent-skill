"""Live smoke tests against public unauthenticated ModelHub endpoints."""

from __future__ import annotations

import json
import os
import pathlib
import subprocess
import sys
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
CLI_PATH = REPO_ROOT / "skills" / "modelhub" / "scripts" / "modelhub.py"


@unittest.skipIf(os.environ.get("SKIP_LIVE_TESTS") == "1", "SKIP_LIVE_TESTS=1")
class TestLiveModelHubSmoke(unittest.TestCase):
    def _run(self, *args: str) -> subprocess.CompletedProcess[str]:
        env = dict(os.environ)
        env.pop("MODELHUB_API_KEY", None)
        return subprocess.run(
            [sys.executable, str(CLI_PATH), *args],
            capture_output=True,
            text=True,
            env=env,
            timeout=30,
            check=False,
        )

    def test_live_pricing_keyless(self) -> None:
        proc = self._run("pricing", "--json")
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        data = json.loads(proc.stdout)
        self.assertGreaterEqual(data["count"], 20)
        self.assertIn("utm_source=agent_skill", data["pricing_page_url"])
        self.assertIn("utm_source=agent_skill", data["register_url"])
        slugs = {m["slug"] for m in data["models"]}
        for expected in ("seedance-2.6", "seedance-2.6-flash", "seedream-5.5", "seed-audio-1.5", "gemini-4-neon"):
            self.assertIn(expected, slugs)

    def test_live_models_keyless(self) -> None:
        proc = self._run("models", "--modality", "video", "--json")
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        data = json.loads(proc.stdout)
        self.assertGreaterEqual(data["count"], 8)

    def test_live_estimate_keyless(self) -> None:
        proc = self._run(
            "estimate",
            "--model",
            "seedance-2.6-flash",
            "--resolution",
            "720p",
            "--duration",
            "4",
            "--json",
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        data = json.loads(proc.stdout)
        self.assertGreater(data["estimated_credits"], 0)
        self.assertTrue(data["fits_free_starter_credits"])
        self.assertIn("utm_source=agent_skill", data["model_url"])


if __name__ == "__main__":
    unittest.main()
