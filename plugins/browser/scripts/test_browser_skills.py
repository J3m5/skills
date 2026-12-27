"""Exercise browser skill packaging without touching a user's browser."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sync_playwright_cli as pw


class PlaywrightSyncTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        base = Path(work.name)
        self.repo = base / "upstream"
        self.repo.mkdir()
        self.git("init", "--quiet")
        self.target = base / "plugin/skills/playwright-cli"
        self.target.mkdir(parents=True)
        self.entry = "[Guide](references/test.md)\n"
        (self.target / "SKILL.md").write_text(self.entry)
        (self.target / "agents").mkdir()
        (self.target / "agents/openai.yaml").write_text("local")
        self.source = self.repo / pw.SOURCE
        (self.source / "references").mkdir(parents=True)
        (self.source / "SKILL.md").write_text("upstream")
        (self.source / "references/test.md").write_text("release")
        (self.repo / "LICENSE").write_text("license")
        (self.repo / "NOTICE").write_text("notice")
        self.commit()
        self.git("tag", "v1")
        self.revision = self.git("rev-parse", "HEAD")
        self.sync(ref="v1")

    def git(self, *args):
        return subprocess.check_output(
            [
                "git",
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=test@example.invalid",
                "-c",
                "commit.gpgsign=false",
                "-c",
                "core.hooksPath=/dev/null",
                *args,
            ],
            cwd=self.repo,
            text=True,
        ).strip()

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "test: update fixture")

    def sync(self, **kwargs):
        with patch.object(
            pw, "fetch", side_effect=AssertionError("unexpected network")
        ):
            return pw.sync(self.target, checkout=self.repo, **kwargs)

    def test_release_preserves_local_guidance_and_licenses(self):
        self.assertEqual((self.target / "SKILL.md").read_text(), self.entry)
        self.assertEqual((self.target / "agents/openai.yaml").read_text(), "local")
        for file in ("LICENSE", "NOTICE", "references/test.md"):
            original = self.source if file.startswith("references/") else self.repo
            self.assertEqual(
                (self.target / file).read_bytes(), (original / file).read_bytes()
            )
        self.assertEqual(pw.pinned_ref(self.target), self.revision)

    def test_offline_default_stays_on_recorded_commit_until_explicit_upgrade(self):
        (self.source / "references/test.md").write_text("new release")
        self.commit()
        self.assertEqual(self.sync(check=True), self.revision)
        self.sync(ref="HEAD")
        self.assertEqual(
            (self.target / "references/test.md").read_text(), "new release"
        )
        self.assertEqual(pw.pinned_ref(self.target), self.git("rev-parse", "HEAD"))
        self.assertEqual((self.target / "SKILL.md").read_text(), self.entry)

    def test_check_reports_drift_without_repair(self):
        guide = self.target / "references/test.md"
        guide.write_text("changed")
        with self.assertRaisesRegex(ValueError, "differ"):
            self.sync(check=True)
        self.assertEqual(guide.read_text(), "changed")
        self.sync()
        self.assertEqual(guide.read_text(), "release")

    def test_broken_release_cannot_replace_working_copy(self):
        for file in (self.source / "references/test.md", self.repo / "LICENSE"):
            with self.subTest(name=file.name):
                file.unlink()
                self.commit()
                with self.assertRaises(ValueError):
                    self.sync(ref="HEAD")
                self.assertEqual(pw.pinned_ref(self.target), self.revision)
                self.assertEqual(
                    (self.target / "references/test.md").read_text(), "release"
                )
                self.git("restore", "--source=v1", "--", str(file))

    def test_missing_pin_does_not_fall_back_to_head(self):
        (self.target / "UPSTREAM.md").write_text("missing")
        with self.assertRaises(ValueError):
            self.sync()


class BrowserCliTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("browser-harness"), "needs Browser Harness")
    def test_strict_check_with_no_daemon(self):
        with tempfile.TemporaryDirectory() as home:
            response = subprocess.run(
                ["browser-harness", "doctor", "--json", "--require-existing-daemon"],
                env={
                    **os.environ,
                    "BH_HOME": home,
                    "BH_RUNTIME_DIR": home,
                    "BU_NAME": "default",
                    "BH_REQUIRE_EXISTING_DAEMON": "1",
                },
                check=False,
                capture_output=True,
                timeout=15,
                text=True,
            )
            state = json.loads(response.stdout)
            self.assertEqual(response.returncode, 1)
            self.assertFalse(state["healthy"])
            self.assertFalse(state["daemon"]["alive"])
            self.assertFalse(state["daemon"]["browser_ready"])

    @unittest.skipUnless(shutil.which("browser-use"), "needs Browser Use")
    def test_browser_use_requires_the_selected_daemon(self):
        with tempfile.TemporaryDirectory() as home:
            response = subprocess.run(
                ["browser-use"],
                input='print("script ran")',
                env={
                    **os.environ,
                    "BH_HOME": home,
                    "BH_RUNTIME_DIR": home,
                    "BU_NAME": "test-headless",
                    "BH_REQUIRE_EXISTING_DAEMON": "1",
                    "BU_AUTOSPAWN": "",
                    "BH_TELEMETRY": "0",
                    "ANONYMIZED_TELEMETRY": "false",
                    "BROWSER_USE_NO_UPDATE_CHECK": "1",
                },
                check=False,
                capture_output=True,
                timeout=15,
                text=True,
            )
            self.assertEqual(response.returncode, 1)
            self.assertIn("required daemon 'test-headless'", response.stderr)
            self.assertNotIn("script ran", response.stdout)

    @unittest.skipUnless(shutil.which("playwright-cli"), "needs Playwright CLI")
    def test_playwright_installation_and_command_discovery(self):
        for args in (["--version"], ["--help", "snapshot"]):
            result = subprocess.check_output(["playwright-cli", *args], timeout=15)
            self.assertTrue(result.strip())


if __name__ == "__main__":
    unittest.main()
