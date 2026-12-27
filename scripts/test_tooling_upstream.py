"""Offline behavior checks for the tooling monitor."""

import io
import json
import os
import subprocess
import tempfile
import unittest
from http.client import IncompleteRead
from pathlib import Path
from unittest.mock import patch

import tooling_upstream as monitor


class MiseDiffTests(unittest.TestCase):
    def inventory(self, tag, command, section):
        return [
            f"docs/cli/{command}.md\0docs/cli/index.md\0docs/{section}.md\0docs/app.js\0",
            f"refs/tags/{tag}:docs/cli/{command}.md\0# `mise {command} ls`\n",
            json.dumps(
                {
                    "properties": {
                        section: {"additionalProperties": {"properties": {"url": {}}}}
                    },
                    "$defs": {"task": {"anyOf": [{"properties": {command: {}}}]}},
                }
            ),
        ]

    def test_local_review(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        repo = Path(tmp.name)

        def git(*args):
            subprocess.run(
                [
                    "git",
                    "-c",
                    "user.name=Test",
                    "-c",
                    "user.email=test@example.org",
                    *args,
                ],
                cwd=repo,
                env={
                    "PATH": os.environ["PATH"],
                    "GIT_CONFIG_NOSYSTEM": "1",
                    "GIT_CONFIG_GLOBAL": os.devnull,
                },
                check=True,
                capture_output=True,
            )

        git("init", "--template=")
        page = repo / "docs/cli/nested/action.md"
        page.parent.mkdir(parents=True)
        schema = repo / "schema/mise.json"
        schema.parent.mkdir()
        for tag, command, section in [
            ("v1.0.0", "previous", "before"),
            ("v1.0.1", "current", "after"),
        ]:
            page.write_text(f"# `mise {command} ls`\n")
            guide = repo / f"docs/{section}.md"
            guide.write_text("Guide")
            schema.write_text(self.inventory(tag, command, section)[2])
            git("add", ".")
            git("commit", "-qm", tag)
            git("tag", tag)
            guide.unlink()
        schema.write_text("uncommitted")
        with (
            patch.object(monitor, "fetch") as api,
            patch("sys.stdout", new_callable=io.StringIO) as output,
        ):
            code = monitor.main(
                ["--json", "--mise-diff", str(repo), "v1.0.0", "v1.0.1"]
            )
        self.assertEqual(code, 3)
        api.assert_not_called()
        self.assertEqual(schema.read_text(), "uncommitted")
        report = json.loads(output.getvalue())
        self.assertTrue(report["changelog"].endswith("/v1.0.1/CHANGELOG.md"))
        self.assertEqual(
            report["changes"],
            {
                "commands": {
                    "added": ["mise current ls"],
                    "removed": ["mise previous ls"],
                },
                "pages": {"added": ["docs/after.md"], "removed": ["docs/before.md"]},
                "sections": {"added": ["after"], "removed": ["before"]},
                "keys": {
                    "added": ["$defs.task.current", "after.*.url"],
                    "removed": ["$defs.task.previous", "before.*.url"],
                },
            },
        )

    def test_unchanged(self):
        old = self.inventory("v1.0.0", "task", "tasks")
        with (
            patch.object(subprocess, "check_output", side_effect=old * 2),
            patch("sys.stdout"),
        ):
            self.assertEqual(
                monitor.main(["--mise-diff", "repo", "v1.0.0", "v1.0.0"]), 0
            )

    def test_missing_tag_or_schema_is_not_removal(self):
        old = self.inventory("v1.0.0", "task", "tasks")
        for incomplete in (
            [subprocess.CalledProcessError(128, "git")],
            [*old[:2], "{}"],
        ):
            with (
                patch.object(subprocess, "check_output", side_effect=old + incomplete),
                patch("sys.stderr"),
                patch("sys.stdout") as output,
            ):
                self.assertEqual(
                    monitor.main(["--mise-diff", "repo", "v1.0.0", "v1.0.0"]), 2
                )
                output.write.assert_not_called()

    def test_only_version_tags(self):
        with (
            patch.object(subprocess, "check_output") as git,
            self.assertRaises(ValueError),
        ):
            monitor.mise_inventory("repo", "main")
        git.assert_not_called()


class WatchTests(unittest.TestCase):
    def setUp(self):
        self.base = json.loads(monitor.BASE.read_text())
        self.old = self.base["usage"]

    def test_inventory(self):
        self.assertEqual(set(self.base), set(monitor.TOOLS))
        for tool, record in self.base.items():
            keys = {"skills", "main_skills", "tree", "tag"}
            if tool == "mise":
                keys.update(("docs", "plugins", "main_plugins"))
            self.assertEqual(keys, set(record))
            self.assertRegex(record["tag"], r"^v\d+\.\d+\.\d+$")
            monitor.digest(record["tree"])
            for key in keys - {"tag", "tree"}:
                if key in ("plugins", "main_plugins"):
                    for sha in record[key].values():
                        monitor.digest(sha)
                elif record[key] is not None:
                    monitor.digest(record[key])

    def test_mise_marketplace_and_plugin_directory(self):
        manifest = "pack/mise/.claude-plugin/plugin.json"
        market = ".claude-plugin/marketplace.json"
        docs = {"path": "docs", "type": "tree", "sha": "a" * 40}
        stable = {"truncated": False, "sha": "b" * 40, "tree": [docs]}
        blob = {"type": "blob", "mode": "100644", "sha": "c" * 40}
        main = dict(
            stable,
            tree=[
                docs,
                dict(blob, path=market),
                dict(blob, path=manifest),
                dict(docs, path="pack/mise", sha="d" * 40),
            ],
        )
        with patch.object(monitor, "fetch", side_effect=[stable, main]) as api:
            row = monitor.snapshot("mise", "v1.0.0")
        self.assertEqual(
            [call.args[0] for call in api.call_args_list],
            ["mise/git/trees/v1.0.0?recursive=1", "mise/git/trees/main?recursive=1"],
        )
        self.assertEqual(row["plugins"], {})
        self.assertEqual(row["main_plugins"], {market: "c" * 40, manifest: "d" * 40})
        # The manifest stays identical while a guide or hook changes its parent tree.
        main["tree"][-1]["sha"] = "e" * 40
        with patch.object(monitor, "fetch", side_effect=[stable, main]):
            edited = monitor.snapshot("mise", "v1.0.0")
        self.assertEqual(
            monitor.changes(row, edited), [f"main_plugins-changed {manifest}"]
        )
        self.assertCountEqual(
            monitor.changes(dict(row, main_plugins={}), row),
            [f"main_plugins-added {market}", f"main_plugins-added {manifest}"],
        )

    def test_plugin_move_and_release(self):
        before = "pack/mise/plugin.json"
        after = "dist/mise/plugin.json"
        tree = {"type": "tree", "sha": "f" * 40, "path": "dist/mise"}
        blob = {"type": "blob", "mode": "100644", "sha": "b" * 40, "path": after}
        inventory = monitor.plugin_inventory([tree, blob])
        base = dict(self.base["mise"], plugins={before: "f" * 40})
        self.assertCountEqual(
            monitor.changes(base, dict(base, plugins=inventory)),
            [f"plugins-removed {before}", f"plugins-added {after}"],
        )

    def test_incomplete_plugin_review(self):
        for entries in (
            [],
            [
                {"path": "docs", "type": "tree", "sha": "d" * 40},
                {
                    "path": "pack/plugin.json",
                    "type": "blob",
                    "mode": "100644",
                    "sha": "c" * 40,
                },
            ],
        ):
            data = {"sha": "a" * 40, "truncated": False, "tree": entries}
            with (
                patch.object(monitor, "fetch", return_value=data),
                self.assertRaises(ValueError),
            ):
                monitor.snapshot("mise", "v1.0.0")
        with patch.object(monitor, "snapshot", side_effect=self.base.__getitem__):
            for bad in (None, {"plugin.json": "invalid"}):
                code, report = monitor.compare(
                    dict(self.base, mise=dict(self.base["mise"], plugins=bad))
                )
                self.assertEqual(code, 2)
                self.assertNotIn("events", report["mise"])
                self.assertEqual(report["usage"]["events"], [])

    def test_no_drift(self):
        with patch.object(monitor, "snapshot", side_effect=self.base.__getitem__):
            code, report = monitor.compare(self.base)
        self.assertEqual(code, 0)
        self.assertTrue(all(not row["events"] for row in report.values()))

    def test_release_without_guide_update(self):
        new = dict(self.old, tag="v99.1.2", tree="f" * 40)
        self.assertEqual(monitor.changes(self.old, new), ["release"])

    def test_tag_changed_in_place(self):
        new = dict(self.old, tree="f" * 40)
        self.assertIn("same-tag-tree-changed", monitor.changes(self.old, new))

    def test_main_before_release(self):
        with patch.object(
            monitor,
            "snapshot",
            side_effect=lambda t: dict(self.base[t], main_skills="a" * 40),
        ):
            code, report = monitor.compare(self.base)
        self.assertEqual(code, 3)
        self.assertEqual(report["usage"]["events"], ["main_skills-changed"])

    def test_skill_lifecycle(self):
        old = dict(self.old, skills=None)
        self.assertEqual(monitor.changes(old, self.old), ["skills-added"])
        self.assertEqual(monitor.changes(self.old, old), ["skills-removed"])

    def test_docs(self):
        old = self.base["mise"]
        self.assertEqual(
            monitor.changes(old, dict(old, docs="f" * 40)), ["docs-changed"]
        )

    def test_api_failure_cannot_mask_other_events(self):
        def partial(tool):
            if tool == "hk":
                raise TimeoutError("synthetic")
            return dict(self.base[tool], tag="v99.1.2")

        with patch.object(monitor, "snapshot", side_effect=partial):
            code, report = monitor.compare(self.base)
        self.assertEqual(code, 2)
        self.assertEqual(report["hk"]["error"], "TimeoutError")
        self.assertIn("release", report["arbitre"]["events"])

    def test_interrupted_mise_download_preserves_other_findings(self):
        def download(tool):
            if tool == "mise":
                raise IncompleteRead(b"")
            return dict(self.base[tool], tag="v99.1.2")

        with patch.object(monitor, "snapshot", side_effect=download):
            code, report = monitor.compare(self.base)
        self.assertEqual(code, 2)
        self.assertEqual(report["mise"]["error"], "IncompleteRead")
        self.assertIn("release", report["hk"]["events"])

    def test_partial_tree_is_not_removal(self):
        with (
            patch.object(monitor, "fetch", return_value={"truncated": True}),
            self.assertRaises(ValueError),
        ):
            monitor.snapshot("usage", "v1.0.0")

    def test_snapshot(self):
        stable = {"sha": "a" * 40, "truncated": False, "tree": []}
        main = dict(stable, tree=[{"path": "skills", "type": "tree", "sha": "b" * 40}])
        release = {"draft": False, "prerelease": False, "tag_name": "v1.2.3"}
        with patch.object(monitor, "fetch", side_effect=[release, stable, main]) as api:
            row = monitor.snapshot("arbitre")
        self.assertIsNone(row["skills"])
        self.assertEqual(row["main_skills"], "b" * 40)
        self.assertEqual(api.call_args_list[1].args, ("arbitre/git/trees/v1.2.3",))


if __name__ == "__main__":
    unittest.main()
