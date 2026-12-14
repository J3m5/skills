"""Exercise Codex discovery in an isolated home, without invoking a model."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
CODEX = shutil.which("codex")
STYLE = os.environ.get("WRITE_LIKE_ME_DIR")


@unittest.skipUnless(CODEX, "Codex CLI required for prompt-input")
class CatalogTests(unittest.TestCase):
    def catalog(self, *folders):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            config = home / ".codex"
            config.mkdir()
            project = home / "project"
            project.mkdir()
            skills = home / ".agents/skills"
            skills.mkdir(parents=True)
            for folder in folders:
                (skills / folder.name).symlink_to(folder, target_is_directory=True)
            result = subprocess.run(
                [CODEX, "debug", "prompt-input", "Draft a review comment."],
                cwd=project,
                env={"HOME": directory, "CODEX_HOME": str(config), "PATH": os.defpath},
                timeout=20,
                capture_output=True,
                text=True,
                check=True,
            )
            return [
                line
                for message in json.loads(result.stdout)
                if message.get("role") == "developer"
                for block in message.get("content", [])
                for line in block.get("text", "").splitlines()
                if line.startswith("- ") and "SKILL.md" in line
            ]

    def test_standalone(self):
        items = self.catalog(SKILL)
        self.assertEqual(
            sum("/write-and-publish/SKILL.md" in line for line in items), 1
        )
        self.assertFalse(any("/write-like-me/SKILL.md" in line for line in items))

    @unittest.skipUnless(STYLE, "Set WRITE_LIKE_ME_DIR to the optional skill directory")
    def test_with_writing_style(self):
        items = self.catalog(SKILL, Path(STYLE).resolve(strict=True))
        for name in ("write-and-publish", "write-like-me"):
            with self.subTest(name=name):
                self.assertEqual(sum(f"/{name}/SKILL.md" in line for line in items), 1)


if __name__ == "__main__":
    unittest.main()
