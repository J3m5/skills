"""Check Codex instruction and skill discovery in an isolated project."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("codex"), "Requires the Codex CLI")
class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name) / "codex"
        self.home.mkdir()
        self.repo = Path(tmp.name) / "project"
        self.service = self.repo / "service"
        self.service.mkdir(parents=True)
        subprocess.run(["git", "init", "-q", self.repo], check=True)
        (self.repo / "AGENTS.md").write_text("ROOT_POLICY_FIXTURE")
        (self.service / "AGENTS.md").write_text("SERVICE_POLICY_FIXTURE")

    def prompt_input(self, cwd):
        result = subprocess.run(
            ["codex", "debug", "prompt-input", "Review service/README.md"],
            cwd=cwd,
            env={**os.environ, "CODEX_HOME": str(self.home)},
            capture_output=True,
            check=False,
            text=True,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.dumps(json.loads(result.stdout))

    def test_instruction_scope_follows_launch_directory(self):
        root = self.prompt_input(self.repo)
        nested = self.prompt_input(self.service)
        self.assertIn("ROOT_POLICY_FIXTURE", root)
        self.assertNotIn("SERVICE_POLICY_FIXTURE", root)
        self.assertIn("ROOT_POLICY_FIXTURE", nested)
        self.assertIn("SERVICE_POLICY_FIXTURE", nested)

    def test_sibling_override_preserves_parent_rule(self):
        (self.service / "AGENTS.override.md").write_text("OVERRIDE_POLICY_FIXTURE")
        nested = self.prompt_input(self.service)
        self.assertIn("ROOT_POLICY_FIXTURE", nested)
        self.assertIn("OVERRIDE_POLICY_FIXTURE", nested)
        self.assertNotIn("SERVICE_POLICY_FIXTURE", nested)

    def test_skill_discovery_needs_no_markdown_link(self):
        installed = self.home / "skills" / SKILL.name
        shutil.copytree(SKILL, installed, ignore=shutil.ignore_patterns(".*", "tests"))
        with (installed / "SKILL.md").open("a") as body:
            body.write("\nSKILL_BODY_FIXTURE\n")
        catalog = self.prompt_input(self.repo)
        self.assertIn("documentation-policy/SKILL.md", catalog)
        self.assertNotIn("SKILL_BODY_FIXTURE", catalog)
