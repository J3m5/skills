"""Check discovery in a temporary home without invoking a browser or model."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
CODEX = shutil.which("codex")


@unittest.skipUnless(CODEX, "Codex CLI required")
class BrowseDiscoveryTests(unittest.TestCase):
    def test_only_installed_on_selected_host(self):
        with tempfile.TemporaryDirectory() as d:
            home = Path(d)
            project = home / "project"
            project.mkdir()
            config = home / ".codex"
            config.mkdir()
            skills = home / ".agents/skills"
            skills.mkdir(parents=True)
            for installed in (False, True):
                if installed:
                    shutil.copytree(SKILL, skills / SKILL.name)
                raw = subprocess.check_output(
                    [CODEX, "debug", "prompt-input", "Check the shared tab."],
                    cwd=project,
                    env={"HOME": d, "CODEX_HOME": str(config), "PATH": os.defpath},
                    timeout=20,
                )
                catalog = [
                    line
                    for message in json.loads(raw)
                    if message.get("role") == "developer"
                    for block in message.get("content", [])
                    for line in block.get("text", "").splitlines()
                    if line.startswith("- browse:") and "/browse/SKILL.md" in line
                ]
                self.assertEqual(len(catalog), int(installed))


if __name__ == "__main__":
    unittest.main()
