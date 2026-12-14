"""Check Codex discovery without a model call, credentials or a real prompt."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
CODEX = shutil.which("codex")


@unittest.skipUnless(CODEX, "Codex CLI required for prompt-input")
class CatalogTests(unittest.TestCase):
    def check_catalog(self, policy, reviewer):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            config = home / ".codex"
            config.mkdir()
            (config / "config.toml").write_text(
                f'approval_policy = "{policy}"\napprovals_reviewer = "{reviewer}"\n'
                'sandbox_mode = "read-only"\n'
            )
            skills = home / ".agents/skills"
            skills.mkdir(parents=True)
            (skills / SKILL.name).symlink_to(SKILL, target_is_directory=True)
            project = home / "project"
            project.mkdir()
            result = subprocess.run(
                [CODEX, "debug", "prompt-input", "Verify the installed version."],
                cwd=project,
                env={"HOME": directory, "CODEX_HOME": str(config), "PATH": os.defpath},
                timeout=20,
                capture_output=True,
                text=True,
                check=True,
            )
            lines = [
                line
                for message in json.loads(result.stdout)
                if message.get("role") == "developer"
                for block in message.get("content", [])
                for line in block.get("text", "").splitlines()
                if line.startswith("- interactive-authentication:")
            ]
            self.assertEqual(len(lines), 1)
            self.assertIn("/interactive-authentication/SKILL.md", lines[0])

    def test_operator_review(self):
        self.check_catalog("on-request", "user")

    def test_automatic_review(self):
        self.check_catalog("on-request", "auto_review")

    def test_no_escalation(self):
        self.check_catalog("never", "user")


if __name__ == "__main__":
    unittest.main()
