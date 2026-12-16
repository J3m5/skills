"""Offline Odoo source-comparison and packaged reference checks."""

import contextlib
import io
import re
import unittest
from unittest.mock import patch

import odoo_upstream as upstream


def inventory(*paths):
    return {
        "truncated": False,
        "tree": [
            {"type": "blob", "mode": "100644", "path": path, "sha": digest}
            for path, digest in paths
        ],
    }


class ComparisonTests(unittest.TestCase):
    def test_upstream_only_and_bundled_changes(self):
        old = inventory(
            ("odoo-review/SKILL.md", "old"),
            ("odoo-security/SKILL.md", "same"),
            ("odoo-web-guidelines/guidelines/old.md", "removed"),
        )
        new = inventory(
            ("odoo-review/SKILL.md", "new"),
            ("odoo-security/SKILL.md", "same"),
            ("odoo-other/SKILL.md", "new"),
        )
        for options, status in [([], 0), (["--check"], 1)]:
            out = io.StringIO()
            replies = [{"sha": "a" * 40}, new, old]
            with (
                patch.object(upstream, "fetch", side_effect=replies),
                contextlib.redirect_stdout(out),
            ):
                self.assertEqual(upstream.main(options), status)
            report = out.getvalue()
            self.assertIn("A [upstream only] skills/odoo-other/SKILL.md", report)
            self.assertIn(
                "D [bundled] skills/odoo-web-guidelines/guidelines/old.md", report
            )
            self.assertIn("M [bundled] skills/odoo-review/SKILL.md", report)
            self.assertNotIn("odoo-security", report)

    def test_reproducible_comparison(self):
        pin = upstream.baseline()
        tree = inventory(("odoo-review/SKILL.md", "same"))
        with (
            patch.object(upstream, "fetch", return_value=tree) as fetch,
            contextlib.redirect_stdout(io.StringIO()),
        ):
            self.assertEqual(upstream.main(["--ref", pin, "--check"]), 0)
            fetch.assert_called_once_with(f"/git/trees/{pin}:skills?recursive=1")

    def test_incomplete_listing_never_reports_no_changes(self):
        tree = inventory(("odoo-security/SKILL.md", "old"))
        for bad in (dict(tree, truncated=True), inventory(), {}):
            with (
                patch.object(upstream, "fetch", return_value=bad),
                self.assertRaises(ValueError),
            ):
                upstream.snapshot("a" * 40)

    def test_invalid_ref(self):
        with patch.object(upstream, "fetch") as fetch, self.assertRaises(ValueError):
            upstream.snapshot("20.0")
        fetch.assert_not_called()


class ReferenceTests(unittest.TestCase):
    def test_skill_references_are_reachable_in_the_plugin(self):
        root = upstream.PLUGIN.resolve()
        todo = list(root.glob("skills/*/SKILL.md"))
        visited = set()
        while todo:
            current = todo.pop()
            if current in visited:
                continue
            visited.add(current)
            for link in re.findall(r"\]\(([^ )#]+)", current.read_text()):
                if link.startswith("https://"):
                    continue
                target = (current.parent / link).resolve()
                self.assertTrue(target.is_relative_to(root) and target.is_file(), link)
                if target.suffix == ".md":
                    todo.append(target)
        self.assertEqual(visited, set(root.rglob("*.md")) - {root / "README.md"})

    def test_upstream_links_cover_each_skill(self):
        text = (upstream.PLUGIN / "references/odoo-20.md").read_text()
        for skill in (upstream.PLUGIN / "skills").glob("*/SKILL.md"):
            self.assertIn(
                f"/tree/{upstream.baseline()}/skills/{skill.parent.name})", text
            )


if __name__ == "__main__":
    unittest.main()
