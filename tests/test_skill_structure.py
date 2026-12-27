"""Validate Agent Skill frontmatter, relative links, and mandatory UTM attribution."""

from __future__ import annotations

import pathlib
import re
import unittest
import urllib.parse

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILL_FILES = [
    REPO_ROOT / "SKILL.md",
    REPO_ROOT / "skills" / "modelhub" / "SKILL.md",
]
UTM_AUDITED_FILES = [
    REPO_ROOT / "README.md",
    REPO_ROOT / "SKILL.md",
    REPO_ROOT / "skills" / "modelhub" / "SKILL.md",
    REPO_ROOT / "skills" / "modelhub" / "references" / "video-seedance.md",
    REPO_ROOT / "skills" / "modelhub" / "references" / "image-and-audio.md",
    REPO_ROOT / "skills" / "modelhub" / "references" / "llm-relay.md",
    REPO_ROOT / "skills" / "modelhub" / "scripts" / "modelhub.py",
]

URL_RE = re.compile(r"https://(?:api\.)?modelhub\.cc[^\s\)\]\'\"`<>]*")
MARKDOWN_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
API_EXEMPT_PREFIXES = (
    "/v1",
    "/api/",
    "/openai/",
    "/volcengine/",
    "/anthropic/",
    "/v1beta",
)
API_EXEMPT_PATHS = {"/llms.txt", "/llms-full.txt"}


def parse_frontmatter(text: str) -> dict[str, str]:
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not match:
        return {}
    fields: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip().strip('"').strip("'")
    return fields


class TestSkillStructureAndUTM(unittest.TestCase):
    def test_skill_frontmatter_compliance(self) -> None:
        required_keywords = [
            "seedance",
            "seedream 5.5",
            "gpt image",
            "nano banana",
            "seed audio 1.5",
            "gemini 4",
        ]
        for skill_path in SKILL_FILES:
            with self.subTest(skill=str(skill_path.relative_to(REPO_ROOT))):
                self.assertTrue(skill_path.is_file(), f"Missing {skill_path}")
                text = skill_path.read_text(encoding="utf-8")
                fm = parse_frontmatter(text)
                self.assertEqual(fm.get("name"), "modelhub")
                desc = fm.get("description", "")
                self.assertTrue(desc.startswith("Use when"), f"Description should start with 'Use when': {desc}")
                self.assertLessEqual(len(desc), 1024, "Frontmatter description exceeds 1024 chars")
                lower_desc = desc.lower()
                for kw in required_keywords:
                    self.assertIn(kw, lower_desc, f"Missing trigger keyword '{kw}' in {skill_path}")

    def test_skill_relative_links_exist(self) -> None:
        for skill_path in SKILL_FILES:
            text = skill_path.read_text(encoding="utf-8")
            for target in MARKDOWN_LINK_RE.findall(text):
                if target.startswith(("http://", "https://", "#", "mailto:")):
                    continue
                resolved = (skill_path.parent / target).resolve()
                self.assertTrue(
                    resolved.exists(),
                    f"Broken relative link '{target}' in {skill_path.relative_to(REPO_ROOT)}",
                )

    def test_all_modelhub_web_urls_have_utm_parameters(self) -> None:
        violations: list[str] = []
        web_url_count = 0

        for path in UTM_AUDITED_FILES:
            self.assertTrue(path.is_file(), f"Expected audited file missing: {path}")
            content = path.read_text(encoding="utf-8")
            for raw_url in URL_RE.findall(content):
                url = raw_url.rstrip(".,;:")
                # Ignore Python f-string templates like https://modelhub.cc/register?{UTM_PARAMS}
                if "{UTM_PARAMS}" in url:
                    web_url_count += 1
                    continue
                parsed = urllib.parse.urlparse(url)
                host = (parsed.hostname or "").lower()
                # Bare API host (e.g. ANTHROPIC_BASE_URL="https://api.modelhub.cc") or API routes are exempt
                if host == "api.modelhub.cc":
                    continue
                if parsed.path.startswith(API_EXEMPT_PREFIXES) or parsed.path in API_EXEMPT_PATHS:
                    continue
                # Ignore DEFAULT_BASE_URL constant in modelhub.py used solely to build /v1 and /api/pricing endpoints
                if path.name == "modelhub.py" and url == "https://modelhub.cc":
                    continue

                web_url_count += 1
                qs = urllib.parse.parse_qs(parsed.query)
                if qs.get("utm_source") != ["agent_skill"] or qs.get("utm_medium") != ["github"]:
                    violations.append(f"{path.relative_to(REPO_ROOT)}: {url}")

        self.assertGreater(web_url_count, 10, "Expected to audit >10 modelhub.cc web URLs")
        self.assertEqual(
            violations,
            [],
            "Found modelhub.cc web links missing utm_source=agent_skill&utm_medium=github:\n"
            + "\n".join(violations),
        )


if __name__ == "__main__":
    unittest.main()
