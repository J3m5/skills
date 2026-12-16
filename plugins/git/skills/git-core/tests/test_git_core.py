"""Offline checks for the Git behavior documented by git-core."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

GIT = shutil.which("git")


@unittest.skipUnless(GIT, "Git is required")
class GitCoreTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home = Path(tmp.name)
        self.repo = home / "repo"
        self.repo.mkdir()
        # Never inherit the caller's repository, index, signing or hook settings.
        self.env = {
            "HOME": str(home),
            "PATH": os.pathsep.join([str(Path(GIT).parent), os.defpath]),
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_EDITOR": "false",
            "GIT_AUTHOR_NAME": "Fixture",
            "GIT_AUTHOR_EMAIL": "test@example.invalid",
            "GIT_COMMITTER_NAME": "Fixture",
            "GIT_COMMITTER_EMAIL": "test@example.invalid",
            "LC_ALL": "C",
        }
        self.git("init", "-q")
        self.git("symbolic-ref", "HEAD", "refs/heads/main")
        for path in ("a", "b", "c"):
            self.write(path, "base")
        self.git("add", "a", "b", "c")
        self.git("commit", "-qm", "base")

    def git(self, *args, status=0, message=None):
        result = subprocess.run(
            [GIT, *args],
            cwd=self.repo,
            env=self.env,
            input=message,
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        self.assertEqual(
            result.returncode, status, (args, result.stderr, result.stdout)
        )
        return result.stdout.rstrip("\n")

    def require_option(self, *command, option):
        result = subprocess.run(
            [GIT, *command, "-h"],
            cwd=self.repo,
            env=self.env,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=10,
            check=False,
        )
        if option not in result.stdout.replace("[no-]", ""):
            self.skipTest(f"Git lacks {' '.join(command)} {option}")

    def write(self, name, text):
        (self.repo / name).write_text(text + "\n", encoding="utf-8")

    def record(self, name, text):
        self.write(name, text)
        self.git("add", "--", name)
        self.git("commit", "-qm", text)
        return self.oid("HEAD")

    def oid(self, ref):
        return self.git("rev-parse", "--verify", ref)

    def versions(self, name):
        return (
            self.git("show", f"HEAD:{name}"),
            self.git("show", f":{name}"),
            (self.repo / name).read_text(encoding="utf-8").rstrip("\n"),
        )

    def test_merge_and_rebase_swap_sides_for_same_edits(self):
        self.git("checkout", "-qb", "topic")
        self.record("a", "feature")
        self.git("checkout", "main")
        self.record("a", "upstream")
        self.git("checkout", "topic")
        for operation, ours, theirs in (
            ("merge", "feature", "upstream"),
            ("rebase", "upstream", "feature"),
        ):
            with self.subTest(operation=operation):
                self.git(operation, "main", status=1)
                self.assertEqual(self.git("show", ":1:a"), "base")
                self.assertEqual(self.git("show", ":2:a"), ours)
                self.assertEqual(self.git("show", ":3:a"), theirs)
                self.git(operation, "--abort")

    def test_modify_delete_has_no_stage_for_the_deleted_side(self):
        self.git("checkout", "-qb", "topic")
        self.git("rm", "a")
        self.git("commit", "-qm", "delete")
        self.git("checkout", "main")
        self.record("a", "edited")
        self.git("merge", "topic", status=1)
        entries = self.git("ls-files", "-u", "--", "a").splitlines()
        self.assertEqual([line.split()[2] for line in entries], ["1", "2"])
        self.assertEqual(self.git("show", ":2:a"), "edited")
        self.git("rm", "--", "a")
        self.assertEqual(self.git("ls-files", "-u"), "")
        self.assertEqual(self.git("diff", "--cached", "--name-status"), "D\ta")

    def test_plain_commit_preserves_unstaged_edit(self):
        self.write("a", "staged")
        self.git("add", "a")
        self.write("a", "local")
        self.git("commit", "-qm", "index")
        self.assertEqual(self.versions("a"), ("staged", "staged", "local"))

    def test_only_uses_working_copy_and_preserves_unrelated_staging(self):
        for name in ("a", "b"):
            self.write(name, "staged")
            self.git("add", name)
            self.write(name, "local")
        self.git("commit", "-qm", "selected", "--only", "--", "a")
        self.assertEqual(self.versions("a"), ("local", "local", "local"))
        self.assertEqual(self.versions("b"), ("base", "staged", "local"))

    def test_only_can_overwrite_staging_hidden_by_diff_head(self):
        self.write("a", "index only")
        self.git("add", "a")
        self.write("a", "base")
        self.write("b", "wanted")
        self.assertEqual(self.git("diff", "HEAD", "--", "a"), "")
        self.assertEqual(self.versions("a"), ("base", "index only", "base"))
        self.git("commit", "-qm", "both", "--only", "--", "a", "b")
        self.assertEqual(self.git("diff", "--name-only", "HEAD^", "HEAD"), "b")
        self.assertEqual(self.versions("a"), ("base", "base", "base"))

    def test_literal_pathspec_protects_bracketed_filename(self):
        for name in ("a", "b", "c", "[abc]"):
            self.write(name, "changed")
        self.git("--literal-pathspecs", "add", "--", "[abc]")
        self.assertEqual(self.git("diff", "--cached", "--name-only", "-z"), "[abc]\0")
        self.git("add", "--", "[abc]")
        self.assertCountEqual(
            self.git("diff", "--cached", "--name-only").splitlines(),
            ["a", "b", "c", "[abc]"],
        )

    def test_hook_can_expand_a_path_limited_commit(self):
        self.require_option("hook", "list", option="--show-scope")
        self.git("config", "hook.extra.event", "pre-commit")
        self.git("config", "hook.extra.command", "git add -- b")
        self.write("a", "selected")
        self.write("b", "extra")
        self.assertIn(
            "extra", self.git("hook", "list", "--show-scope", "-z", "pre-commit")
        )
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "")
        self.git("commit", "-qm", "selected", "--only", "--", "a")
        self.assertEqual(
            self.git("diff", "--name-only", "HEAD^", "HEAD").splitlines(), ["a", "b"]
        )

    def test_message_cleanup_can_remove_headings(self):
        text = "feat: change\n\n# Why\n\nReason\n"
        for mode, expected in (
            ("default", text.rstrip()),
            ("strip", "feat: change\n\nReason"),
        ):
            with self.subTest(mode=mode):
                self.git(
                    "-c",
                    f"commit.cleanup={mode}",
                    "commit",
                    "--allow-empty",
                    "-q",
                    "-F",
                    "-",
                    message=text,
                )
                self.assertEqual(self.git("log", "-1", "--format=%B"), expected)

    def test_documented_commit_survives_cleanup(self):
        guide = Path(__file__).resolve().parents[1] / "references/commits-and-index.md"
        example = (
            guide.read_text(encoding="utf-8")
            .split("```text\n", 1)[1]
            .split("\n```", 1)[0]
        )
        for mode in ("default", "strip", "whitespace", "verbatim", "scissors"):
            with self.subTest(mode=mode):
                self.git(
                    "-c",
                    f"commit.cleanup={mode}",
                    "commit",
                    "--allow-empty",
                    "-q",
                    "-F",
                    "-",
                    message=example + "\n",
                )
                recorded = self.git("log", "-1", "--format=%B")
                self.assertEqual(recorded, example)
                self.assertIn("\n\nWhy\n\n", recorded)
                self.assertIn("\n\nWhat changed\n\n", recorded)
                self.assertEqual(
                    self.git("interpret-trailers", "--parse", message=recorded + "\n"),
                    "Refs: #42",
                )

    def test_no_optional_locks_preserves_index_metadata(self):
        index = self.repo / ".git/index"
        os.utime(self.repo / "a", (1_700_000_000, 1_700_000_000))
        before = index.read_bytes()
        self.assertEqual(
            self.git("--no-optional-locks", "status", "--porcelain=v2", "-z"), ""
        )
        self.assertEqual(index.read_bytes(), before)

    def test_explicit_untracked_mode_overrides_config(self):
        self.git("config", "status.showUntrackedFiles", "no")
        self.write("new file", "untracked")
        self.assertEqual(self.git("status", "--porcelain=v2", "-z"), "")
        output = self.git(
            "--no-optional-locks",
            "status",
            "--porcelain=v2",
            "-z",
            "--untracked-files=normal",
        )
        self.assertEqual(output, "? new file\0")

    def test_resolved_is_atomic_and_ignores_unrelated_edits(self):
        self.require_option("add", option="--resolved")
        self.git("checkout", "-qb", "topic")
        for branch in ("topic", "main"):
            self.git("checkout", "-q", branch)
            for name in ("a", "b"):
                self.write(name, branch)
            self.git("commit", "-aqm", branch)
        self.git("merge", "topic", status=1)
        self.write("a", "resolved")
        self.write("c", "local")
        unmerged = self.git("ls-files", "-u")
        self.assertTrue(unmerged)
        self.git("add", "--resolved", "--", "a", "b", "c", status=128)
        self.assertEqual(self.git("ls-files", "-u"), unmerged)
        self.write("b", "resolved")
        self.git("add", "--resolved", "--", "a", "b", "c")
        self.assertEqual(self.git("ls-files", "-u"), "")
        self.assertEqual(
            self.git("diff", "--cached", "--name-only").splitlines(), ["a", "b"]
        )
        self.assertEqual(self.versions("c"), ("base", "base", "local"))

    def test_history_fixup_preview_and_head_scope(self):
        self.require_option("history", "fixup", option="--empty")
        target = self.record("a", "target")
        self.git("branch", "middle")
        tip = self.record("b", "tip")
        self.write("a", "correction")
        self.git("add", "a")
        self.write("a", "unstaged")
        args = ("history", "fixup", target, "--empty=abort")
        preview = self.git(*args, "--dry-run")
        self.assertIn("refs/heads/middle", preview)
        self.assertIn("refs/heads/main", preview)
        self.assertEqual((self.oid("main"), self.oid("middle")), (tip, target))
        self.assertEqual(self.versions("a"), ("target", "correction", "unstaged"))
        self.git(*args, "--update-refs=head")
        self.assertEqual(self.oid("middle"), target)
        self.assertNotEqual(self.oid("HEAD"), tip)
        self.assertEqual(self.git("show", "HEAD^:a"), "correction")
        self.assertEqual(self.versions("a"), ("correction", "correction", "unstaged"))

    def test_restack_after_squash_excludes_old_parent(self):
        self.require_option("rebase", option="--update-refs")
        self.git("checkout", "-qb", "parent")
        self.record("a", "first")
        parent = self.record("b", "second")
        self.git("checkout", "-qb", "child")
        child = self.record("c", "child")
        self.git("branch", "independent")
        self.git("checkout", "-q", "main")
        self.git("merge", "--squash", "parent")
        self.git("commit", "-qm", "squash")
        self.assertEqual(self.git("rev-list", "--count", "main..child"), "3")
        self.git(
            "-c",
            "rebase.updateRefs=true",
            "rebase",
            "--no-update-refs",
            "--onto",
            "main",
            parent,
            "child",
        )
        self.assertEqual(self.oid("child^"), self.oid("main"))
        self.assertEqual(self.oid("child^{tree}"), self.oid(child + "^{tree}"))
        self.assertEqual(self.oid("parent"), parent)
        self.assertEqual(self.oid("independent"), child)

    def test_delete_merged_respects_upstream_and_protection(self):
        self.require_option("branch", option="--delete-merged")
        self.git("branch", "--no-track", "untracked")
        for name in ("eligible", "protected"):
            self.git("branch", "--track", name, "main")
        self.git("config", "branch.protected.deleteMerged", "false")
        self.record("a", "ahead")
        args = ("--delete-merged", "main", "*")
        before = self.git("show-ref", "--heads")
        preview = self.git("branch", "--dry-run", *args)
        self.assertIn("eligible", preview)
        self.assertEqual(self.git("show-ref", "--heads"), before)
        self.git("branch", *args)
        remaining = self.git("branch", "--format=%(refname:short)").splitlines()
        self.assertCountEqual(remaining, ["main", "untracked", "protected"])


if __name__ == "__main__":
    unittest.main()
