"""Exercise the actual scanner and Git hook against disposable local repositories."""

import os
import random
import shlex
import shutil
import string
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("privacy.py")
PRIVATE = "fixture.host+internal"
CONFIG = ".privacy.local.toml"


def synthetic_token():
    rng = random.Random(73)
    return "ghp_" + "".join(rng.choices(string.ascii_letters + string.digits, k=36))


class PrivacyChecks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.repo = root / "repo"
        self.repo.mkdir()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Example")
        self.git("config", "user.email", "sample@example.invalid")
        self.git("init", "-q", "--bare", str(root / "remote.git"))
        self.git("remote", "add", "origin", str(root / "remote.git"))
        (self.repo / "scripts").mkdir()
        shutil.copy(SCRIPT, self.repo / "scripts")
        # A nested mise exec resolves tools in this fixture, outside the
        # parent checkout. Exercise the real privacy fragment in isolation.
        project = SCRIPT.parents[1]
        for name in (
            "mise.toml",
            "mise.lock",
            "hk.pkl",
            "hk/privacy.pkl",
            "hk/lib/Capability.pkl",
        ):
            dest = self.repo / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(project / name, dest)
        self.env.update(MISE_TRUSTED_CONFIG_PATHS=str(self.repo), MISE_AUTO_INSTALL="0")
        (self.repo / ".gitignore").write_text("/" + CONFIG + "\n")
        self.local = self.repo / CONFIG
        self.local.write_text(f'literals = ["{PRIVATE}"]\n')
        self.content = self.repo / "guide.md"
        self.content.write_text("git@gitlab.com:example/demo.git\nuser@example.test\n")
        self.hook = self.repo / ".git/hooks/pre-push"

    def invoke(self, *cmd, ok=True):
        result = subprocess.run(
            cmd,
            check=False,
            cwd=self.repo,
            env=self.env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=30,
        )
        self.assertNotIn(PRIVATE.lower(), result.stdout.lower())
        self.assertNotIn(synthetic_token(), result.stdout)
        self.assertEqual(result.returncode == 0, ok, result.stdout)
        return result.stdout

    def git(self, *args, ok=True):
        return self.invoke("git", *args, ok=ok)

    def scan(self, *args, ok=True):
        return self.invoke(sys.executable, "-B", "scripts/privacy.py", *args, ok=ok)

    def commit(self, message="docs: update sample"):
        self.git("add", "-A")
        self.git("commit", "-qm", message)

    def test_public_examples_and_ignored_config(self):
        self.scan()
        self.git("add", "-f", CONFIG)
        self.assertIn("tracked", self.scan(ok=False))

    def test_private_data_in_untracked_files_and_names(self):
        email = "reader@" + "demo.invalid"
        self.content.write_text(
            "\n".join(
                [
                    PRIVATE.upper(),
                    email,
                    "/home" + "/someone/project",
                    "192." + "168.0.1",
                    "example." + "ts.net",
                ]
            )
        )
        (self.repo / PRIVATE).touch()
        output = self.scan(ok=False)
        for word in (
            "email",
            "home path",
            "private IP",
            "private DNS",
            "file name",
            "private local value",
        ):
            self.assertIn(word, output)
        self.assertNotIn(email, output)

    def test_scanner_reports_only_location(self):
        self.content.write_text("one\ntwo\n" + synthetic_token() + "\n")
        self.assertIn("guide.md:3: possible secret", self.scan(ok=False))

    def test_fail_closed(self):
        self.local.write_text("literals = [" + PRIVATE)
        self.scan(ok=False)
        self.local.unlink()
        self.env["PATH"] = str(self.repo / "bin")
        (self.repo / "bin").mkdir()
        (self.repo / "bin/git").symlink_to(shutil.which("git"))
        self.scan(ok=False)

    def test_unignored_private_settings_are_rejected(self):
        (self.repo / ".gitignore").write_text("")
        self.assertIn("must be ignored", self.scan(ok=False))

    def test_rename_of_public_blob_to_private_name(self):
        self.scan("--install")
        self.commit()
        self.git("push", "origin", "main")
        self.content.rename(self.repo / PRIVATE)
        self.commit()
        self.assertIn("file name", self.git("push", "origin", "main", ok=False))

    def test_forced_config_in_intermediate_commit(self):
        self.scan("--install")
        self.git("add", "-f", CONFIG)
        self.commit()
        self.git("rm", "--cached", CONFIG)
        self.commit()
        self.assertIn(
            "push contains local settings", self.git("push", "origin", "main", ok=False)
        )

    def require_config_hooks(self):
        if subprocess.run(
            ["git", "hook", "list", "pre-push"],
            cwd=self.repo,
            env=self.env,
            capture_output=True,
            check=False,
        ).returncode not in (0, 1):
            self.skipTest("Git lacks config hooks")

    def test_migrate_legacy_launcher(self):
        self.require_config_hooks()
        mise = shlex.quote(shutil.which("mise"))
        self.hook.write_text(
            f'#!/bin/sh\nexec {mise} exec -- python3 -B scripts/privacy.py --pre-push "$1"\n'
        )
        self.scan("--install")
        self.assertFalse(self.hook.exists())
        self.commit(PRIVATE)
        self.assertIn(
            "private local value", self.git("push", "origin", "main", ok=False)
        )

    def test_global_hook_names_do_not_authorize_legacy_removal(self):
        self.require_config_hooks()
        self.env["GIT_CONFIG_GLOBAL"] = str(self.repo.parent / "global")
        for event in ("pre-commit", "pre-push"):
            self.git("config", "--global", f"hook.hk-{event}.command", "true")
            self.git("config", "--global", f"hook.hk-{event}.event", event)
        mise = shlex.quote(shutil.which("mise"))
        legacy = f'#!/bin/sh\nexec {mise} exec -- python3 -B scripts/privacy.py --pre-push "$1"\n'
        self.hook.write_text(legacy)
        self.scan("--install", ok=False)
        self.assertEqual(self.hook.read_text(), legacy)

    def test_missing_hook_config_blocks_publication(self):
        self.require_config_hooks()
        self.scan("--install")
        self.commit()
        for filename in ("hk/privacy.pkl", "hk.pkl"):
            with self.subTest(filename=filename):
                path = self.repo / filename
                path.rename(self.repo / "disabled")
                try:
                    self.assertIn(
                        "privacy configuration",
                        self.git("push", "origin", "main", ok=False),
                    )
                    self.assertEqual(self.git("ls-remote", "origin"), "")
                finally:
                    (self.repo / "disabled").rename(path)

    def test_partial_global_install_cannot_report_success(self):
        self.require_config_hooks()
        self.env["GIT_CONFIG_GLOBAL"] = str(self.repo.parent / "global")
        self.git(
            "config", "--global", "hook.hk-pre-commit.command", "hk run pre-commit"
        )
        self.git("config", "--global", "hook.hk-pre-commit.event", "pre-commit")
        self.assertIn("missing active", self.scan("--install", ok=False))

    def test_installer_requires_active_privacy_step(self):
        (self.repo / "hk/privacy.pkl").unlink()
        self.scan("--install", ok=False)

    def test_existing_hook_preserved(self):
        self.hook.parent.mkdir(exist_ok=True)
        self.hook.write_text("custom")
        self.scan("--install", ok=False)
        self.assertEqual(self.hook.read_text(), "custom")

    def test_push_rejects_intermediate_commit_and_preserves_remote(self):
        self.scan("--install")
        self.scan("--install")
        self.commit()
        self.git("push", "origin", "main")
        before = self.git("ls-remote", "origin")
        self.content.write_text(PRIVATE)
        self.commit()
        self.content.write_text("clean again\n")
        self.commit()
        result = self.git("push", "origin", "main", ok=False)
        self.assertIn("private local value", result)
        self.assertEqual(before, self.git("ls-remote", "origin"))

    def test_push_uses_git_objects_and_checks_all_refs(self):
        self.scan("--install")
        self.commit()
        self.git("branch", "public")
        self.content.write_text(synthetic_token())
        self.commit()
        self.content.write_text("uncommitted cleanup")
        result = self.git("push", "origin", "public", "main", ok=False)
        self.assertIn("possible secret", result)
        self.assertEqual("", self.git("ls-remote", "origin"))

    def test_commit_and_annotated_tag_messages(self):
        self.scan("--install")
        self.commit()
        self.git("push", "origin", "main")
        self.git("tag", "-a", "v1", "-m", PRIVATE)
        self.assertIn("private local value", self.git("push", "origin", "v1", ok=False))
        self.content.write_text("changed")
        self.commit(PRIVATE)
        self.assertIn(
            "private local value", self.git("push", "origin", "main", ok=False)
        )

    def test_new_branch_uses_only_destination_history(self):
        self.local.write_text("literals = []")
        self.scan("--install")
        self.commit(PRIVATE)
        self.git("push", "origin", "main")
        self.local.write_text(f'literals = ["{PRIVATE}"]')
        self.git("push", "origin", "main:another")
        self.git("init", "-q", "--bare", "../other.git")
        self.git("remote", "add", "other", "../other.git")
        self.assertIn(
            "private local value", self.git("push", "other", "main", ok=False)
        )

    def test_missing_local_settings_block_push(self):
        self.local.unlink()
        self.scan("--install")
        self.assertEqual(self.local.stat().st_mode & 0o777, 0o600)
        self.commit()
        self.local.unlink()
        self.assertIn(
            "missing local settings", self.git("push", "origin", "main", ok=False)
        )


if __name__ == "__main__":
    unittest.main()
