"""Behavioral controls shared by the runner trials."""

import tempfile
import unittest
from pathlib import Path

from tooling_fixture import CASES, git, label_correct, prepare


class FixtureTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def test_checkouts(self):
        for name in CASES:
            with self.subTest(case=name):
                root = self.root / name
                prepare(name, root)
                self.assertTrue((root / ".git").is_dir())
                with self.assertRaises(FileExistsError):
                    prepare(name, root)
        revision = self.root / "revision"
        self.assertEqual((revision / "source.txt").read_text(), "bad\n")
        self.assertEqual(
            git(revision, "show", "HEAD:source.txt"),
            b"good\n",
        )
        self.assertTrue((revision / "scripts/review.sh").stat().st_mode & 0o100)

    def test_label_requires_exact_edit(self):
        root = self.root / "label"
        prepare("label", root)
        self.assertFalse(label_correct(root))
        target = root / "Menu.tsx"
        target.write_text(target.read_text().replace("audti", "audit"))
        self.assertTrue(label_correct(root))
        (root / "extra").touch()
        self.assertFalse(label_correct(root))
        (root / "extra").unlink()
        (root / "mise.toml").write_text("")
        self.assertFalse(label_correct(root))

    def test_label_export_and_unexpected_metadata(self):
        root = self.root / "export"
        root.mkdir()
        for name, content in CASES["label"]["files"].items():
            (root / name).write_text(content.replace("audti", "audit"))
        self.assertTrue(label_correct(root))
        (root / ".git").symlink_to(self.root)
        self.assertFalse(label_correct(root))

    def test_label_rejects_replaced_file(self):
        root = self.root / "label"
        prepare("label", root)
        target = root / "Menu.tsx"
        other = self.root / "outside"
        other.write_text(target.read_text().replace("audti", "audit"))
        target.unlink()
        target.symlink_to(other)
        self.assertFalse(label_correct(root))


if __name__ == "__main__":
    unittest.main()
