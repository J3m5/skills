"""Offline behavior checks for mise on POSIX."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

MISE = shutil.which("mise")


@unittest.skipUnless(MISE and os.name == "posix", "requires mise and a POSIX shell")
class MiseTests(unittest.TestCase):
    def example(self, guide, language):
        path = Path(__file__).resolve().parents[2] / guide / "SKILL.md"
        _, start, rest = path.read_text().partition(f"```{language}\n")
        example, end, _ = rest.partition("```")
        self.assertTrue(start and end, f"Missing {language} example in {guide}")
        return example

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        self.project = home / "project"
        self.project.mkdir()
        self.config = self.project / "mise.toml"
        self.env = {
            "HOME": str(home),
            "PATH": os.defpath,
            "GIT_CONFIG_NOSYSTEM": "1",
            "MISE_OFFLINE": "1",
            "MISE_TRUSTED_CONFIG_PATHS": str(self.project),
            "MISE_NOT_FOUND_AUTO_INSTALL": "0",
        }

    def mise(self, *args):
        process = subprocess.run(
            [MISE, *args],
            check=False,
            cwd=self.project,
            env=self.env,
            text=True,
            capture_output=True,
            timeout=15,
        )
        self.assertEqual(process.returncode, 0, process.stderr)
        return process.stdout

    def test_repository_preview_preserves_the_destination(self):
        self.config.write_text(self.example("mise-bootstrap", "toml"))
        target = self.project.parent / "src/demo"
        plan = json.loads(self.mise("bootstrap", "plan", "--json", "--unprivileged"))
        (repo,) = plan["resources"]
        self.assertEqual(repo["id"], {"kind": "repo", "name": str(target)})
        self.assertEqual(repo["action"], "create")
        preview = self.mise("bootstrap", "repos", "apply", "--dry-run")
        self.assertIn("--branch stable", preview)
        self.assertFalse(target.exists())

    def test_scaffold_help_and_destination(self):
        task = self.project / "mise-tasks/scaffold/demo"
        task.parent.mkdir(parents=True)
        task.write_text(self.example("mise-scaffolding", "bash"))
        task.chmod(0o700)
        self.config.write_text("")
        help_text = self.mise("run", "--raw", "scaffold:demo", "--help")
        self.assertIn("destination", help_text)
        result = self.mise("run", "--raw", "scaffold:demo", "team demo")
        self.assertEqual(result.strip(), "team demo")
        self.assertFalse((self.project / "team demo").exists())

    def test_task_includes_replace_defaults_and_last_entry_wins(self):
        local = self.project / "mise-tasks/check"
        local.parent.mkdir()
        local.write_text("#!/bin/sh\necho local\n")
        local.chmod(0o700)
        (self.project / "shared.toml").write_text('check = "echo shared"\n')
        for includes, expected in [
            ([], "local"),
            (["shared.toml"], "shared"),
            (["shared.toml", "mise-tasks"], "local"),
            (["mise-tasks", "shared.toml"], "shared"),
        ]:
            with self.subTest(includes=includes):
                config = (
                    f"[task_config]\nincludes = {json.dumps(includes)}\n"
                    if includes
                    else ""
                )
                self.config.write_text(config)
                self.assertEqual(self.mise("run", "--raw", "check").strip(), expected)

    def test_local_override_wins_and_inherits_shared_values(self):
        self.config.write_text('[env]\nSHARED = "common"\nMODE = "default"\n')
        (self.project / "mise.local.toml").write_text('[env]\nMODE = "local"\n')
        output = self.mise("exec", "--", "sh", "-c", 'echo "$SHARED/$MODE"')
        self.assertEqual(output.strip(), "common/local")

    def test_unactivated_child_uses_project_executable(self):
        (self.project / "bin").mkdir()
        probe = self.project / "bin/review-probe"
        probe.write_text('#!/bin/sh\necho "$CONTEXT"\n')
        probe.chmod(0o755)
        self.config.write_text('[env]\n_.path = ["./bin"]\nCONTEXT = "child"\n')
        self.assertIsNone(shutil.which(probe.name, path=self.env["PATH"]))
        self.assertEqual(self.mise("exec", "--", probe.name).strip(), "child")

    def test_task_arguments_remain_distinct(self):
        self.config.write_text("""[tasks.arguments]
run = "printf '%s\\\\n'"
""")
        out = self.mise("run", "--raw", "arguments", "--", "--force", "two words")
        self.assertEqual(out.splitlines(), ["--force", "two words"])

    def test_execution_skip_and_artifact_restore(self):
        self.config.write_text("""[settings]
experimental = true
[tasks.build]
cache.enabled = true
sources = ["input"]
outputs = ["result"]
run = "cp input result && echo ran >> trace"
""")
        (self.project / "input").write_text("data")
        output = self.project / "result"
        for expected in ("passed", "skipped", "cached"):
            with self.subTest(expected=expected):
                if expected == "cached":
                    output.unlink()
                report = self.project / f"{expected}.json"
                # Raw mode disables artifact caching in this fixture.
                self.mise("run", "--report-file", str(report), "build")
                data = json.loads(report.read_text())
                self.assertEqual(data["status"], "passed")
                self.assertEqual(
                    [(t["name"], t["status"]) for t in data["tasks"]],
                    [("build", expected)],
                )
                self.assertEqual(output.read_text(), "data")
                self.assertEqual((self.project / "trace").read_text(), "ran\n")

        # A raw rebuild cannot restore the stored artifact.
        output.unlink()
        self.mise("run", "--raw", "build")
        self.assertEqual(output.read_text(), "data")
        self.assertEqual((self.project / "trace").read_text(), "ran\nran\n")

    def test_identical_generated_output_keeps_consumer_fresh(self):
        self.config.write_text("""[settings.task]
source_freshness_hash_contents = true
[tasks.generate]
sources = ["input"]
outputs = ["generated"]
run = "cut -c1 input > generated && echo generate >> trace"
[tasks.consume]
depends = ["generate"]
sources = ["generated"]
outputs = ["final"]
run = "cp generated final && echo consume >> trace"
""")
        for value, calls in (("alpha", 2), ("apple", 3), ("banana", 5)):
            (self.project / "input").write_text(value + "\n")
            self.mise("run", "--raw", "consume")
            trace = (self.project / "trace").read_text().splitlines()
            self.assertEqual(
                trace,
                ["generate", "consume", "generate", "generate", "consume"][:calls],
            )
            self.assertEqual((self.project / "final").read_text(), value[0] + "\n")

    def test_skill_sync_preserves_source_and_unmanaged_directory(self):
        subprocess.run(
            ["git", "init", "-q"], cwd=self.project, env=self.env, check=True
        )
        for name in ("demo", "local"):
            source = self.project / "owned" / name
            source.mkdir(parents=True)
            (source / "SKILL.md").write_text(
                f"---\nname: {name}\ndescription: Fixture.\n---\n"
            )
        target = self.project / ".agents/skills"
        (target / "local").mkdir(parents=True)
        existing = target / "local/SKILL.md"
        existing.write_text("handwritten")
        settings = "[settings]\nexperimental = true\n"
        self.config.write_text(
            settings
            + '[skills.demo]\nsource = "path:owned/demo"\n[skills.local]\nsource = "path:owned/local"\n'
        )
        listed = json.loads(self.mise("skills", "ls", "--json"))
        self.assertCountEqual(
            [(s["name"], s["tool"]) for s in listed],
            [
                ("local", "path:owned/local"),
                ("demo", "path:owned/demo"),
                ("mise", "mise"),
            ],
        )
        self.mise("skills", "sync")
        self.assertFalse(os.path.lexists(target / "mise"))
        link = target / "demo"
        self.assertTrue(link.is_symlink())
        self.assertTrue(link.samefile(self.project / "owned/demo"))
        self.assertEqual(existing.read_text(), "handwritten")
        self.config.write_text(settings)
        self.mise("skills", "sync", "--prune")
        self.assertFalse(os.path.lexists(link))
        self.assertTrue((self.project / "owned/demo/SKILL.md").is_file())
        self.assertEqual(existing.read_text(), "handwritten")


if __name__ == "__main__":
    unittest.main()
