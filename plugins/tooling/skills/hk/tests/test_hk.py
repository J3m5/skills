"""Offline hook checks for hk 2.16 and Git on POSIX."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

CONFIG = """amends "hk:/Config.pkl"
import "hk:/Builtins.pkl"
steps {
  ["whitespace"] = (Builtins.trailing_whitespace) { glob = List("**/*.txt") }
}
hooks {
  ["pre-commit"] { fix = false }
}
"""


@unittest.skipUnless(
    os.name == "posix" and shutil.which("hk") and shutil.which("git"),
    "requires hk and Git on POSIX",
)
class HookTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        hk = Path(shutil.which("hk"))
        # Resolve the selected binary before isolating HOME. A shim needs the real config.
        if hk.parent.name == "shims" and shutil.which("mise"):
            hk = Path(
                subprocess.check_output(
                    ["mise", "which", "hk"], text=True, timeout=10
                ).strip()
            )
        cls.bin_dir = hk.parent

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        self.repo = home / "repo"
        self.repo.mkdir()
        self.env = {
            "PATH": os.pathsep.join([str(self.bin_dir), os.defpath]),
            "HOME": str(home),
            "GIT_CONFIG_NOSYSTEM": "1",
            "HK_PKL_OFFLINE": "1",
            "HK_CACHE": "0",
        }
        self.cmd("git", "init", "-q")
        self.cmd("git", "config", "user.name", "Hook fixture")
        self.cmd("git", "config", "user.email", "fixture@example.invalid")
        (self.repo / "hk.pkl").write_text(CONFIG)
        self.file = self.repo / "sample.txt"
        self.file.write_text("original\n")
        self.cmd("git", "add", "sample.txt")
        self.cmd("git", "commit", "-qm", "Baseline")

    def cmd(self, *args, status=0):
        proc = subprocess.run(
            args,
            check=False,
            cwd=self.repo,
            env=self.env,
            text=True,
            capture_output=True,
            timeout=15,
        )
        self.assertEqual(proc.returncode, status, proc.stdout + proc.stderr)
        return proc.stdout

    def plan(self, path):
        return json.loads(self.cmd("hk", "check", "--plan", "--json", path))["steps"]

    def test_bundled_imports_validate_offline(self):
        validation = json.loads(self.cmd("hk", "validate", "--json"))
        self.assertTrue(validation["valid"])
        self.assertEqual(validation["warnings"], [])

    def test_override_can_replace_or_amend_shared_steps(self):
        local = self.repo / "hk.local.pkl"
        local.write_text(CONFIG.replace('"whitespace"', '"other"'))
        self.assertEqual([s["name"] for s in self.plan("sample.txt")], ["other"])
        local.write_text('amends "./hk.pkl"\n')
        self.assertEqual([s["name"] for s in self.plan("sample.txt")], ["whitespace"])

    def test_glob_includes_and_excludes(self):
        (self.repo / "ignored.md").write_text("extra  \n")

        def included(path):
            return [s["name"] for s in self.plan(path) if s["status"] == "included"]

        self.assertEqual(included("sample.txt"), ["whitespace"])
        self.assertEqual(included("ignored.md"), [])

    def test_failed_check_reports_step_and_keeps_file(self):
        self.file.write_text("problem  \n")
        result = json.loads(
            self.cmd(
                "hk",
                "check",
                "--check",
                "--safe",
                "--format",
                "json",
                "sample.txt",
                status=1,
            )
        )
        self.assertEqual(result["status"], "failed")
        (step,) = result["steps"]
        self.assertEqual((step["name"], step["status"]), ("whitespace", "failed"))
        self.assertIn("read", [e["effect"] for e in step["effects"]])
        self.assertEqual(self.file.read_text(), "problem  \n")

    def test_partial_commit_checks_index_and_restores_worktree(self):
        self.cmd("hk", "install")
        self.file.write_text("indexed  \n")
        self.cmd("git", "add", "sample.txt")
        self.file.write_text("working\n")

        def snapshot():
            return (self.cmd("git", "show", ":sample.txt"), self.file.read_text())

        self.assertEqual(snapshot(), ("indexed  \n", "working\n"))
        result = json.loads(
            self.cmd("hk", "check", "--staged", "--check", "--format", "json")
        )
        self.assertEqual([s["status"] for s in result["steps"]], ["passed"])
        self.cmd("git", "hook", "run", "pre-commit", status=1)
        self.assertEqual(snapshot(), ("indexed  \n", "working\n"))
        # Invert the two states to rule out a hook that always fails.
        self.file.write_text("indexed\n")
        self.cmd("git", "add", "sample.txt")
        self.file.write_text("working  \n")
        self.cmd("git", "hook", "run", "pre-commit")
        self.assertEqual(snapshot(), ("indexed\n", "working  \n"))


if __name__ == "__main__":
    unittest.main()
