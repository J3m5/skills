"""Offline behavior checks for the tooling monitor."""

import json
import unittest
from unittest.mock import patch

import tooling_upstream as monitor


class WatchTests(unittest.TestCase):
    def setUp(self):
        self.base = json.loads(monitor.BASE.read_text())
        self.old = self.base["usage"]

    def test_inventory(self):
        self.assertEqual(set(self.base), set(monitor.TOOLS))
        for tool, record in self.base.items():
            keys = {"skills", "main_skills", "tree", "tag"}
            if tool == "mise":
                keys.add("docs")
            self.assertEqual(keys, set(record))
            self.assertRegex(record["tag"], r"^v\d+\.\d+\.\d+$")
            monitor.digest(record["tree"])
            for key in keys - {"tag", "tree"}:
                if record[key] is not None:
                    monitor.digest(record[key])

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
