"""Exercise the real hk launchers in a local repository with synthetic inputs."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def needs(*names):
    return unittest.skipUnless(
        all((ROOT / "hk" / f"{name}.pkl").is_file() for name in names),
        f"disabled capability: {', '.join(names)}",
    )


class HookTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.repo = root / "repo"
        self.repo.mkdir()
        self.env = {
            k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "HK_"))
        }
        self.env.update(
            GIT_CONFIG_GLOBAL=os.devnull,
            GIT_CONFIG_NOSYSTEM="1",
            MISE_AUTO_INSTALL="0",
            MISE_TRUSTED_CONFIG_PATHS=str(root),
            MISE_STATE_DIR=str(root / "state"),
            HK_CACHE_DIR=str(root / "cache"),
        )
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Example")
        self.git("config", "user.email", "sample@example.invalid")
        for name in (
            ".gitattributes",
            "mise.toml",
            "mise.lock",
            "hk.pkl",
            ".gitignore",
            ".oxfmtrc.json",
            "typos.toml",
            "ruff.toml",
            ".rumdl.toml",
        ):
            shutil.copy(ROOT / name, self.repo)
        shutil.copytree(ROOT / "hk", self.repo / "hk")
        scripts = self.repo / "scripts"
        scripts.mkdir()
        for name in ("privacy.py", "check_outgoing.py", "plugins.py"):
            shutil.copy(ROOT / "scripts" / name, scripts)
        # Copy only the public catalog and skill metadata the validator needs.
        for pattern in (
            "README.md",
            "AGENTS.md",
            ".agents/plugins/marketplace.json",
            ".claude-plugin/marketplace.json",
            "plugins/*/plugin.json",
            "plugins/*/skills/*/SKILL.md",
            "plugins/*/skills/*/agents/openai.yaml",
        ):
            for source in ROOT.glob(pattern):
                dest = self.repo / source.relative_to(ROOT)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(source, dest)
        self.skill = self.repo / "plugins/tooling/skills/mise/SKILL.md"
        self.file = self.repo / "sample.py"
        self.file.write_text("answer = 42\n")
        self.commit()
        self.invoke("mise", "run", "--raw", "hooks:install")

    def invoke(self, *args, ok=True):
        result = subprocess.run(
            args,
            check=False,
            cwd=self.repo,
            env=self.env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=60,
        )
        self.assertEqual(result.returncode == 0, ok, result.stdout)
        return result.stdout

    def git(self, *args, ok=True):
        return self.invoke("git", *args, ok=ok)

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "test: sample")

    @needs("ruff")
    def test_partial_commit_and_explicit_repair(self):
        self.file.write_text("answer=42\n")
        self.git("add", "sample.py")
        staged = self.git("diff", "--cached")
        self.file.write_text("answer = 43\n")
        result = self.git("commit", "-qm", "test: partial", ok=False)
        self.assertIn("ruff-format", result)
        self.assertEqual(self.file.read_text(), "answer = 43\n")
        self.assertEqual(self.git("diff", "--cached"), staged)
        self.file.write_text("answer=44\n")
        self.invoke("hk", "fix", "--safe", "--no-stage", "sample.py")
        self.assertEqual(self.file.read_text(), "answer = 44\n")
        self.assertEqual(self.git("diff", "--cached"), staged)
        self.commit()

    @needs("ruff", "typos")
    def test_remove_and_restore_capability(self):
        self.file.write_text("answer=42\n")
        fragment = self.repo / "hk/ruff.pkl"
        disabled = self.repo / "disabled.pkl"
        self.invoke("hk", "check", "sample.py", ok=False)
        fragment.rename(disabled)
        self.invoke("hk", "check", "sample.py")
        doc = self.repo / "notes.md"
        doc.write_text("# te" + "h example\n")
        self.assertIn("typos", self.invoke("hk", "check", "notes.md", ok=False))
        disabled.rename(fragment)
        self.invoke("hk", "check", "sample.py", ok=False)

    @needs("skills")
    def test_deletion_only_commit(self):
        self.git("rm", "-q", str(self.skill))
        output = self.git("commit", "-qm", "test: deletion", ok=False)
        self.assertIn("SKILL.md", output)

    def test_imported_markdown_stays_intact(self):
        path = self.repo / "plugins/browser/skills/playwright-cli/references/example.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        original = "# Te" + "h  title  " + "\n"
        path.write_text(original)
        self.invoke(
            "hk", "fix", "--safe", "--no-stage", str(path.relative_to(self.repo))
        )
        self.assertEqual(original, path.read_text())

    @needs("marketplace")
    def test_check_pushed_commits(self):
        self.git("init", "-q", "--bare", "../remote.git")
        self.git("remote", "add", "origin", "../remote.git")
        # A small task records the actual checkout and can fail independently of HEAD.
        path = self.repo / "mise.toml"
        path.write_text(
            path.read_text().split('[tasks."plugins:check"]')[0]
            + """
[tasks."plugins:check"]
run = 'git rev-parse HEAD >> "$PROBE" && test ! -f broken'
"""
        )
        self.invoke("oxfmt", "mise.toml")
        probe = self.repo.parent / "checked"
        self.env["PROBE"] = str(probe)
        self.commit()
        good = self.git("rev-parse", "HEAD").strip()
        self.git("branch", "alias")
        (self.repo / "broken").touch()
        self.commit()
        bad = self.git("rev-parse", "HEAD").strip()
        self.git("switch", "-q", "alias")
        self.file.write_text("local edits\n")
        self.git("push", "origin", "alias", "alias:copy", "main", ok=False)
        self.assertCountEqual(probe.read_text().splitlines(), [good, bad])
        self.assertEqual(self.git("ls-remote", "origin"), "")
        self.assertEqual(self.file.read_text(), "local edits\n")
        self.assertEqual(self.git("worktree", "list").count("\n"), 1)
        probe.write_text("")
        self.git("push", "origin", "alias", "alias:copy")
        self.git("push", "origin", ":copy")
        self.assertEqual(probe.read_text().splitlines(), [good])


if __name__ == "__main__":
    unittest.main()
