"""Rehearse a marketplace upgrade and rollback using disposable local Git origins."""

import io
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
MARKET = "j3m5-skills"
BASELINES = {
    "0.7.0": "3460335b6ed854593ad537296a2a68ed57fd818f",
    "0.8.1": "b64a61e6c76261403d4226f8dc04a4a5ca7b85b7",
}


class MigrationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        home = Path(temp.name)
        self.origin = home / "origin"
        self.project = home / "project"
        self.profile = home / ".codex"
        self.profile.mkdir()
        self.config = self.profile / "config.toml"
        self.env = {
            "HOME": temp.name,
            "CODEX_HOME": str(self.profile),
            "PATH": os.defpath,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_ALLOW_PROTOCOL": "file",
            "GIT_TERMINAL_PROMPT": "0",
        }
        self.binary = shutil.which("codex")
        self.assertIsNotNone(self.binary, "Install Codex CLI to run the migration test")
        self.url = "https://example.invalid/fixture/market.git"
        self.run_cmd("git", "init", "-qb", "main", str(self.project), cwd=home)
        self.git("init", "-qb", "main", str(self.origin))
        self.git(
            "config", "--global", f"url.{self.origin.as_uri()}.insteadOf", self.url
        )

    def run_cmd(self, *args, cwd=None):
        result = subprocess.run(
            args,
            check=False,
            cwd=cwd or self.project,
            env=self.env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=40,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def git(self, *args):
        return self.run_cmd("git", *args)

    def codex(self, *args):
        return self.run_cmd(self.binary, *args)

    def snapshot(self):
        self.git("-C", str(self.origin), "add", ".")
        self.git(
            "-C",
            str(self.origin),
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=demo@example.invalid",
            "commit",
            "-qm",
            "fixture",
        )

    def catalog(self):
        messages = json.loads(self.codex("debug", "prompt-input", "Check this project"))
        return sorted(
            name
            for message in messages
            for block in message.get("content", [])
            for name in re.findall(
                r"^- ([\w-]+:[\w-]+): \(file:", block.get("text", ""), re.MULTILINE
            )
        )

    def switch(self, active):
        text = self.config.read_text()
        for name, enabled in active.items():
            section = f'[plugins."{name}@{MARKET}"]\nenabled = '
            self.assertIn(section, text)
            text = text.replace(
                section + str(not enabled).lower(), section + str(enabled).lower()
            )
        self.config.write_text(text)

    def rehearse(self, version):
        # Reading the baseline from Git keeps old files out of the published plugins.
        archive = subprocess.check_output(
            [
                "git",
                "archive",
                "--format=zip",
                BASELINES[version],
                ".agents/plugins",
                "plugins",
            ],
            cwd=REPO,
        )
        with zipfile.ZipFile(io.BytesIO(archive)) as files:
            files.extractall(self.origin)
        self.snapshot()
        self.codex("plugin", "marketplace", "add", self.url)
        previous = ["engineering-skills", "odoo-skills"]
        for name in previous:
            self.codex("plugin", "add", f"{name}@{MARKET}")
        before = self.catalog()
        self.assertIn("engineering-skills:git-core", before)
        self.assertIn("odoo-skills:odoo-review", before)
        for folder in ("plugins", ".agents/plugins"):
            shutil.rmtree(self.origin / folder)
            shutil.copytree(REPO / folder, self.origin / folder)
        shutil.copytree(REPO / ".claude-plugin", self.origin / ".claude-plugin")
        self.snapshot()
        result = json.loads(
            self.codex("plugin", "marketplace", "upgrade", MARKET, "--json")
        )
        self.assertEqual(result["errors"], [])
        new = ["git", "gitlab", "odoo"]
        for name in new:
            self.codex("plugin", "add", f"{name}@{MARKET}")
        profile = {
            "engineering-skills": False,
            "odoo-skills": False,
            "git": True,
            "gitlab": False,
            "odoo": False,
        }
        self.switch(profile)
        with self.config.open("a") as out:
            out.write(f'\n[projects."{self.project}"]\ntrust_level = "trusted"\n')
        project_config = self.project / ".codex/config.toml"
        project_config.parent.mkdir()
        project_config.write_text(f'[plugins."gitlab@{MARKET}"]\nenabled = true\n')
        expected = ["git:git-core", "gitlab:gitlab-ci", "gitlab:glab"]
        self.assertEqual(self.catalog(), expected)
        # Re-enable the old plugins before retiring their caches.
        project_config.unlink()
        self.switch({name: name in previous for name in previous + new})
        self.assertEqual(self.catalog(), before)
        self.switch(profile)
        for name in previous:
            self.codex("plugin", "remove", f"{name}@{MARKET}")
        self.assertEqual(self.catalog(), ["git:git-core"])
        project_config.write_text(f'[plugins."odoo@{MARKET}"]\nenabled = true\n')
        self.assertEqual(
            self.catalog(),
            [
                "git:git-core",
                "odoo:odoo-guidelines",
                "odoo:odoo-review",
                "odoo:odoo-security",
                "odoo:odoo-web-guidelines",
            ],
        )

    def test_from_070(self):
        self.rehearse("0.7.0")

    def test_from_081(self):
        self.rehearse("0.8.1")


if __name__ == "__main__":
    unittest.main()
