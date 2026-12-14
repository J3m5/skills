"""Check project scoping and local CI behavior without a server or Docker."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]


def executable(name):
    override = os.environ.get(name.upper() + "_BIN")
    if override:
        return override
    path = shutil.which(name)
    if path and Path(path).parent.name == "shims" and shutil.which("mise"):
        result = subprocess.run(
            ["mise", "which", name], check=False, capture_output=True, text=True
        )
        return result.stdout.strip() if result.returncode == 0 else None
    return path


CODEX, GLAB, GLCI = map(executable, ("codex", "glab", "glci"))


class GitLabTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.repo = self.home / "project"
        self.repo.mkdir()
        (self.home / ".codex").mkdir()
        self.env = {
            "HOME": str(self.home),
            "CODEX_HOME": str(self.home / ".codex"),
            "PATH": os.defpath,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GLAB_CHECK_UPDATE": "false",
        }
        self.call("git", "init", "-q")

    def call(self, *args, cwd=None, check=True):
        return subprocess.run(
            args,
            cwd=cwd or self.repo,
            env=self.env,
            check=check,
            capture_output=True,
            text=True,
            timeout=30,
        )

    def catalog(self, cwd):
        output = self.call(CODEX, "debug", "prompt-input", "GitLab CI", cwd=cwd)
        return sorted(
            line.split(":", 1)[0][2:]
            for message in json.loads(output.stdout)
            if message.get("role") == "developer"
            for block in message.get("content", [])
            for line in block.get("text", "").splitlines()
            if line.startswith(("- glab:", "- gitlab-ci-skill:"))
        )

    @unittest.skipUnless(CODEX and GLAB, "Codex and glab required")
    def test_project_and_nested_checkout(self):
        skills = self.repo / ".agents/skills"
        cli = skills / "glab"
        cli.mkdir(parents=True)
        native = self.call(GLAB, "skills", "get", "glab").stdout
        (cli / "SKILL.md").write_text(native)
        (skills / SKILL.name).symlink_to(SKILL)
        self.assertEqual(self.catalog(self.repo), [SKILL.name, "glab"])
        child = self.repo / "child"
        child.mkdir()
        self.call("git", "init", "-q", cwd=child)
        self.assertEqual(self.catalog(child), [])
        links = child / ".agents/skills"
        links.mkdir(parents=True)
        (links / "glab").symlink_to(cli)
        self.assertEqual(self.catalog(child), ["glab"])
        (links / SKILL.name).symlink_to(SKILL)
        self.assertEqual(self.catalog(child), [SKILL.name, "glab"])

    @unittest.skipUnless(GLCI, "glci required")
    def test_local_checks(self):
        # Expose only glci. The wrapper must never reach a real container engine.
        tools = self.home / "bin"
        tools.mkdir()
        for name, path in (
            ("glci", GLCI),
            ("bash", "/bin/bash"),
            ("git", shutil.which("git")),
            ("uname", shutil.which("uname")),
        ):
            (tools / name).symlink_to(path)
        self.env["PATH"] = str(tools)
        for config, valid in (
            ("job:\n  script: echo sample\n", True),
            ("job:\n  stage: missing\n  script: echo sample\n", False),
            ("job: [\n", False),
        ):
            with self.subTest(config=config):
                (self.repo / ".gitlab-ci.yml").write_text(config)
                lint = self.call(GLCI, "lint", check=False)
                self.assertEqual(lint.returncode == 0, valid, lint.stderr)
                result = self.call(
                    "bash", SKILL / "scripts/verify.sh", "auto", check=False
                )
                self.assertEqual(result.returncode, lint.returncode, result.stderr)
                if valid:
                    graph = self.call(
                        GLCI, "show", "--plain", "--context", "merge_request"
                    )
                    self.assertIn("job", graph.stdout)
                    self.assertIn("job", result.stdout)


if __name__ == "__main__":
    unittest.main()
