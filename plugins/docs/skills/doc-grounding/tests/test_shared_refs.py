"""Exercise the actual mise workspace with two consumers and local Git only."""

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets/workspace"


class References(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        self.root = home / "references"
        shutil.copytree(ASSETS, self.root)
        (self.root / "projects").mkdir()
        self.env = {
            "PATH": os.environ["PATH"],
            "HOME": str(home),
            "TMPDIR": str(home),
            "MISE_CEILING_PATHS": str(home),
            "MISE_TRUSTED_CONFIG_PATHS": str(self.root),
            "MISE_OFFLINE": "1",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_ALLOW_PROTOCOL": "file",
        }
        self.src = home / "upstream"
        self.call("git", "init", "-b", "main", self.src)
        (self.src / "docs").mkdir()
        (self.src / ".gitignore").write_text("ignored.md\n")
        self.pins = []
        for version in ("first", "second"):
            (self.src / "docs/index.md").write_text(version)
            (self.src / "example.py").write_text(f"print('{version}')")
            self.call("git", "-C", self.src, "add", ".")
            self.call(
                "git",
                "-C",
                self.src,
                "-c",
                "user.name=Tester",
                "-c",
                "user.email=test@example.org",
                "commit",
                "-m",
                version,
            )
            self.pins.append(self.call("git", "-C", self.src, "rev-parse", "HEAD"))

    def call(self, *args, ok=True):
        result = subprocess.run(
            args,
            cwd=self.root,
            env=self.env,
            check=False,
            text=True,
            capture_output=True,
        )
        self.assertEqual(result.returncode == 0, ok, result.stderr + result.stdout)
        return result.stdout.strip()

    def task(self, action, *args, **kwargs):
        return self.call("mise", "run", "--raw", f"refs:{action}", *args, **kwargs)

    def pin(self, name, revision):
        (self.root / f"projects/{name}.toml").write_text(
            f'[git.demo]\nurl = "{self.src.as_uri()}"\npath = "demo.git"\n'
            f'bare = true\nref = "{revision}"\ndocs = "docs/index.md"\n'
        )

    def test_share_diverge_and_run_independently(self):
        (self.root / "mise.origins.toml").write_text(
            f'[bootstrap.repos]\n"~/references/demo.git" = {{ url = "{self.src.as_uri()}", bare = true }}\n'
        )
        self.call("mise", "-E", "origins", "bootstrap", "repos", "apply", "--yes")
        self.pin("one", self.pins[0])
        self.pin("two", self.pins[0])
        self.assertEqual(len(json.loads(self.task("list"))), 2)
        self.task("check", ok=False)
        first = Path(self.task("prepare", "one", "demo"))
        self.assertEqual(first, Path(self.task("prepare", "two", "demo")))
        self.pin("two", self.pins[1])
        second = Path(self.task("prepare", "two", "demo"))
        self.assertNotEqual(first, second)
        self.assertEqual((second / "docs/index.md").read_text(), "second")
        self.assertEqual((first / "docs/index.md").read_text(), "first")
        self.task("check")
        trial = Path(self.task("trial", "one", "demo"))
        self.assertEqual(self.call("python3", "-I", trial / "example.py"), "first")
        self.assertFalse((trial / ".git/objects/info/alternates").exists())
        self.assertEqual(self.call("git", "-C", trial, "remote"), "")
        (trial / "example.py").write_text("changed")
        self.task("check")
        (first / "docs/index.md").write_text("local")
        self.task("prepare", "one", "demo", ok=False)
        self.assertEqual((first / "docs/index.md").read_text(), "local")
        self.assertEqual(self.task("path", "two", "demo"), str(second))

    def test_static_profile_and_file_drift(self):
        self.call(
            "git",
            "-C",
            self.src,
            "remote",
            "add",
            "origin",
            "https://example.org/demo.git",
        )
        profile = self.root / "projects/existing.toml"
        profile.write_text(
            f'[bootstrap.repos]\n"~/upstream" = {{ url = "https://example.org/demo.git", ref = "{self.pins[1]}" }}\n'
            f'[file.spec]\npath = "schema.json"\nsha256 = "{hashlib.sha256(b"{}").hexdigest()}"\n'
        )
        schema = self.root / "schema.json"
        schema.write_text("{}")
        self.task("check")
        ignored = self.src / "ignored.md"
        ignored.write_text("not from upstream")
        self.task("path", "existing", "upstream", ok=False)
        ignored.unlink()
        schema.write_text("[]")
        self.task("check", ok=False)
        self.assertEqual(self.task("path", "existing", "upstream"), str(self.src))
        self.call(
            "git", "-C", self.src, "update-index", "--assume-unchanged", "example.py"
        )
        self.task("path", "existing", "upstream", ok=False)
        self.call(
            "git", "-C", self.src, "update-index", "--no-assume-unchanged", "example.py"
        )
        self.call("git", "-C", self.src, "checkout", "--detach", self.pins[0])
        self.task("trial", "existing", "upstream", ok=False)
        self.assertEqual(
            self.call("git", "-C", self.src, "rev-parse", "HEAD"), self.pins[0]
        )

    def test_trial_preserves_git_object_format(self):
        upstream = self.root / "other"
        self.call("git", "init", "--object-format=sha256", upstream)
        self.call(
            "git",
            "-C",
            upstream,
            "-c",
            "user.name=Tester",
            "-c",
            "user.email=test@example.org",
            "commit",
            "--allow-empty",
            "-m",
            "root",
        )
        rev = self.call("git", "-C", upstream, "rev-parse", "HEAD")
        url = "https://example.org/other.git"
        self.call("git", "-C", upstream, "remote", "add", "origin", url)
        (self.root / "projects/new.toml").write_text(
            f'[git.test]\nurl = "{url}"\npath = "other"\nref = "{rev}"\n'
        )
        trial = self.task("trial", "new", "test")
        self.assertEqual(self.call("git", "-C", trial, "rev-parse", "HEAD"), rev)
