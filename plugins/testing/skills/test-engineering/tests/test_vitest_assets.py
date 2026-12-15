"""Offline consistency checks for the bundled Vitest documentation."""

import hashlib
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "assets" / "vitest"
MANIFEST = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
RELEASES = MANIFEST["releases"]


def digest(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


class VitestAssetsTests(unittest.TestCase):
    def test_manifest(self):
        repo = "https://github.com/vitest-dev/vitest"
        self.assertEqual(MANIFEST["schema_version"], 1)
        self.assertEqual(MANIFEST["repository"], repo)
        self.assertCountEqual([r["tag"].split(".")[0] for r in RELEASES], ["v4", "v5"])
        exports = set()
        for release in RELEASES:
            tag, commit = release["tag"], release["commit"]
            self.assertRegex(commit, r"^[a-f0-9]{40}$")
            self.assertEqual(release["source_url"], f"{repo}/tree/{commit}/docs")
            paths = set()
            for doc in release["documents"]:
                source = doc["upstream_path"]
                with self.subTest(tag=tag, source=source):
                    self.assertNotIn(source, paths)
                    paths.add(source)
                    self.assertTrue(source.startswith("docs/"))
                    self.assertEqual(
                        doc["upstream_url"], f"{repo}/blob/{commit}/{source}"
                    )
                    self.assertRegex(doc["source_sha256"], r"^[a-f0-9]{64}$")
                    for include in doc["included_sources"]:
                        self.assertRegex(include["sha256"], r"^[a-f0-9]{64}$")
                    folder = {"shared": "shared", "version_specific": tag}[
                        doc["comparison"]["storage"]
                    ]
                    self.assertEqual(
                        doc["local_path"], f"{folder}/{source.removeprefix('docs/')}"
                    )
                    exports.add(doc["local_path"])
            self.assertEqual(len(paths), 10)
        actual = {p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*.md")}
        self.assertEqual(exports, actual - {"index.md"})

    def test_export_digests(self):
        for release in RELEASES:
            for doc in release["documents"]:
                path = doc["local_path"]
                with self.subTest(tag=release["tag"], path=path):
                    self.assertEqual(digest(path), doc["export_sha256"])

    def test_license(self):
        self.assertEqual(MANIFEST["license"], "LICENSE")
        for release in RELEASES:
            with self.subTest(tag=release["tag"]):
                self.assertEqual(digest("LICENSE"), release["license_sha256"])

    def test_index_links_by_version_and_topic(self):
        lines = (ROOT / "index.md").read_text(encoding="utf-8").splitlines()
        header, _, *rows = [
            [cell.strip() for cell in line.strip("|").split("|")]
            for line in lines
            if line.startswith("|")
        ]
        versions = {f"Vitest {r['tag'][1:]}": r["documents"] for r in RELEASES}
        self.assertCountEqual(header[1:], versions.keys())
        for row in rows:
            self.assertEqual(len(row), len(header))
        for column, version in enumerate(header[1:], start=1):
            with self.subTest(version=version):
                docs = versions[version]
                self.assertCountEqual(
                    [row[0] for row in rows], [d["title"] for d in docs]
                )
                targets = {d["title"]: d["local_path"] for d in docs}
                for row in rows:
                    link = re.fullmatch(r"\[[^]]+\]\(([^)]+)\)", row[column])
                    self.assertIsNotNone(link, row[column])
                    self.assertEqual(link[1], targets[row[0]], row[0])


if __name__ == "__main__":
    unittest.main()
