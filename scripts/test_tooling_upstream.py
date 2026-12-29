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

import tooling_coverage as guides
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
                "flags": {"added": [], "removed": []},
                "aliases": {"added": [], "removed": []},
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

    def test_official_entry_point_from_tag_not_manual_pages(self):
        rows = self.inventory("v1.0.0", "skills", "tools")
        rows[0] += "skills/mise/SKILL.md\0docs/cli/skills/index.md\0"
        rows[1] += "refs/tags/v1.0.0:docs/cli/skills/index.md\0# `mise skills`\n"
        rows.append("Run `mise skills ls`.")
        with patch.object(subprocess, "check_output", side_effect=rows):
            report = monitor.inventory_report("repo", "v1.0.0")
        self.assertNotIn("skills/mise/SKILL.md", report["inventory"]["pages"])
        self.assertEqual(
            report["official_evidence"]["mise skills ls"], ["skills/mise/SKILL.md:1"]
        )

    def test_flag_only_release_and_alias_change(self):
        old = self.inventory("v1.0.0", "skills", "tools")
        new = self.inventory("v1.0.1", "skills", "tools")
        for rows, tag, alias, flag in (
            (old, "v1.0.0", "list", "--old"),
            (new, "v1.0.1", "show", "-b --bump"),
        ):
            prefix = f"refs/tags/{tag}:docs/cli/skills.md\0"
            rows[1] += (
                f"{prefix}- **Aliases:** `{alias}`\n{prefix}- **`{flag}`** — details\n"
            )
        with (
            patch.object(subprocess, "check_output", side_effect=old + new),
            patch("sys.stdout", new_callable=io.StringIO) as output,
        ):
            code = monitor.main(["--json", "--mise-diff", "repo", "v1.0.0", "v1.0.1"])
        self.assertEqual(code, 3)
        report = json.loads(output.getvalue())
        self.assertEqual(
            report["changes"]["flags"],
            {"added": ["mise skills ls --bump"], "removed": ["mise skills ls --old"]},
        )
        self.assertIn(
            "mise skills ls -b -> mise skills ls --bump",
            report["changes"]["aliases"]["added"],
        )
        self.assertEqual(report["unmentioned"]["flags"], ["mise skills ls --bump"])

    def test_broken_flag_reference_is_incomplete(self):
        rows = self.inventory("v1.0.0", "skills", "tools")
        rows[1] += (
            "refs/tags/v1.0.0:docs/cli/skills.md\0- **Usage:** `mise skills ls [FLAGS]`\n"
        )
        with (
            patch.object(subprocess, "check_output", side_effect=rows),
            patch("sys.stderr"),
            patch("sys.stdout") as output,
        ):
            self.assertEqual(monitor.main(["--mise-inventory", "repo", "v1.0.0"]), 2)
            output.write.assert_not_called()


class GuideCoverageTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.skill = self.root / "mise/SKILL.md"
        self.ref = self.root / "mise/references/tasks.md"
        self.ref.parent.mkdir(parents=True)
        self.skill.write_text("[Tasks](references/tasks.md#flags)\n")
        self.ref.write_text("")
        pages, lines = set(), []
        for name, entries in {
            "mise": ["- **`-E --env <ENV>`**"],
            "mise exec": ["- **Aliases:** `x`", "- **`--flake[=FLAKE]`**"],
            "mise dotfiles": ["- **Aliases:** `dot`"],
            "mise dotfiles diff": ["- **`-n --dry-run`**"],
            "mise deps": [],
            "mise deps upgrade": ["- **`--bump`**"],
            "mise run": [
                "- **`--at <REV>`**",
                "- **`--at-setup <CMD>`**",
                "- **`-C --cd <DIR>`**",
                "- **`--raw`**",
            ],
            "mise watch": ["- **`-n`**"],
        }.items():
            page = "docs/cli/" + name.replace(" ", "/") + ".md"
            pages.add(page)
            for entry in [f"# `{name}`", *entries]:
                lines.append(f"tag:{page}\0{entry}")
        self.inventory = {
            **monitor.cli_inventory("\n".join(lines), "tag", pages),
            "sections": {"bootstrap", "packages", "tasks"},
            "keys": {
                "bootstrap.packages",
                "bootstrap.repeat",
                "$defs.task",
                "tasks.*.run",
            },
        }

    def test_incomplete_docs_are_not_removals(self):
        for entries in [
            ["- **Usage:** `mise status [-J --json]`", "- **`-h --help`**"],
            ["- **Usage:** `mise status [FLAGS]`", "- **`-h --help`**"],
            ["- **`-f --first`**", "- **`-f --other`**"],
            ["- **Aliases:** `x`, truncated"],
            ["- **`--truncated"],
        ]:
            with self.subTest(entries=entries), self.assertRaises(ValueError):
                page = "docs/cli/status.md"
                lines = "\n".join(
                    f"tag:{page}\0{entry}" for entry in ["# `mise status`", *entries]
                )
                monitor.cli_inventory(lines, "tag", {page})

    def test_command_flags_and_nested_sections(self):
        self.ref.write_text(
            "`mise x --flake=.` and `mise dot diff -n`\n"
            "```sh\nMISE_TASK_LOGS=1 mise -E dev run -C sub --at-setup true --raw test\nmise watch -n\n```\n"
            "`mise deps upgrade npm --bump`\n"
            "```toml\n[bootstrap.packages]\n[tasks.test]\n```\n"
        )
        report = guides.coverage(self.inventory, self.root)
        evidence = report["evidence"]
        self.assertEqual(evidence["mise exec --flake"], ["mise/references/tasks.md:1"])
        self.assertIn("mise dotfiles diff --dry-run", evidence)
        self.assertIn("mise --env", evidence)
        self.assertIn("mise run --cd", evidence)
        self.assertIn("mise run --raw", evidence)
        self.assertIn("mise run --at-setup", evidence)
        self.assertIn("mise watch -n", evidence)
        self.assertIn("mise deps upgrade --bump", evidence)
        self.assertIn("mise run --at", report["unmentioned"]["flags"])
        self.assertIn("bootstrap.packages", evidence)
        self.assertEqual(report["unmentioned"]["sections"], ["packages"])
        self.assertEqual(report["unmentioned"]["keys"], ["bootstrap.repeat"])

    def test_pass_through_unlinked_and_prose_do_not_count(self):
        self.ref.write_text(
            "[Cycle](tasks.md)\n"
            "`mise x -- tool --flake` and `mise run demo --at`\n"
            "`mise deps` and plain prose about mise deps upgrade.\n"
            "A standalone `--bump` or `--flake` has no owner.\n"
        )
        self.ref.with_name("unused.md").write_text("`mise deps upgrade`")
        other = self.root / "mise/tests"
        other.mkdir()
        (other / "example.md").write_text("`mise deps upgrade`")
        result = guides.coverage(self.inventory, self.root)
        self.assertIn("mise deps upgrade", result["unmentioned"]["commands"])
        for flag in ("mise exec --flake", "mise run --at", "mise deps upgrade --bump"):
            self.assertIn(flag, result["unmentioned"]["flags"])

    def test_official_guidance_is_separate_from_local_mentions(self):
        self.ref.write_text("`mise x --flake`")
        report = guides.coverage(
            self.inventory,
            self.root,
            "`mise exec --flake` and `mise deps upgrade`. [Manual](docs/cli.md)",
        )
        self.assertEqual(report["official_only"], ["mise deps upgrade"])
        self.assertEqual(
            report["official_evidence"]["mise exec --flake"], ["skills/mise/SKILL.md:1"]
        )
        self.assertNotIn("mise deps upgrade", report["unmentioned"]["commands"])
        self.assertIn("mise deps upgrade --bump", report["unmentioned"]["flags"])

    def test_inventory_json_is_stable_and_read_only(self):
        with (
            patch.object(
                monitor, "mise_inventory", return_value=(self.inventory, None)
            ),
            patch.object(monitor, "fetch") as api,
        ):
            with patch("sys.stdout", new_callable=io.StringIO) as output:
                self.assertEqual(
                    monitor.main(["--mise-inventory", "repo", "v1.0.0", "--json"]), 0
                )
            report = json.loads(output.getvalue())
            self.assertEqual(report["tag"], "v1.0.0")
            self.assertEqual(report["inventory"]["aliases"]["mise x"], "mise exec")
            self.assertIn("mise deps upgrade", report["inventory"]["commands"])
            self.assertEqual(report["inventory"]["flags"], self.inventory["flags"])
            api.assert_not_called()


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
            if tool in monitor.HERDR:
                keys.update(("manual", "main_manual"))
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

    def test_herdr_tags_and_manuals(self):
        refs = [
            {"ref": "refs/tags/" + tag}
            for tag in ("v0.1.10", "v0.1.9", "v0.2.0-rc.1", "vnightly")
        ]
        for tool, path in monitor.HERDR.items():
            manual = {"path": path, "type": "blob", "mode": "100644", "sha": "a" * 40}
            stable = {"truncated": False, "sha": "b" * 40, "tree": [manual]}
            main = dict(stable, tree=[dict(manual, sha="c" * 40)])
            with patch.object(
                monitor, "fetch", side_effect=[refs, stable, main]
            ) as api:
                row = monitor.snapshot(tool)
            self.assertEqual(monitor.repository(tool), "herdrdev/" + tool)
            self.assertEqual(
                [call.args[0] for call in api.call_args_list],
                [
                    f"{tool}/git/matching-refs/tags/v",
                    f"{tool}/git/trees/v0.1.10?recursive=1",
                    f"{tool}/git/trees/master?recursive=1",
                ],
            )
            self.assertEqual(row["manual"], "a" * 40)
            self.assertEqual(row["main_manual"], "c" * 40)
            self.assertEqual(
                monitor.changes(row, dict(row, manual=None, main_manual="b" * 40)),
                ["manual-removed", "main_manual-changed"],
            )
            with (
                patch.object(monitor, "fetch", return_value=[]),
                self.assertRaises(ValueError),
            ):
                monitor.snapshot(tool)
            with (
                patch.object(
                    monitor, "fetch", return_value=dict(stable, truncated=True)
                ),
                self.assertRaises(ValueError),
            ):
                monitor.snapshot(tool, "v1.0.0")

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
