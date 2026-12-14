import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class SnapshotCliTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.docs = self.root / "docs"
        self.dest = self.docs / "current"
        self.dest.mkdir(parents=True)
        self.manifest = {
            "name": "fixture",
            "kind": "project-dependency",
            "installed_version": "1",
            "source_type": "local",
            "chosen_docs_source": str(self.root / "source"),
        }
        (self.dest / "manifest.json").write_text(json.dumps(self.manifest))

    def cli(self, script, *args, check=True):
        return subprocess.run(
            [sys.executable, "-B", SCRIPTS / script, *args],
            cwd=self.root,
            text=True,
            capture_output=True,
            check=check,
            env={
                **os.environ,
                "PATH": str(self.root) + os.pathsep + os.environ["PATH"],
            },
        )

    def exporter(self, filename="guide.md"):
        # Exercise the actual child process streams without using the network.
        exe = self.root / "mdzilla"
        exe.write_text(
            f"#!{sys.executable}\n"
            "import sys\nfrom pathlib import Path\n"
            "out = Path(sys.argv[-1])\nout.mkdir()\n"
            f"(out / {filename!r}).write_text('new docs')\n"
            "print('Exported one page')\n"
        )
        exe.chmod(0o755)

    def catalog(self):
        output = self.cli("update_catalog.py", "--docs-root", self.docs)
        return json.loads(output.stdout)["entries"]

    def test_manifest_alone_fails_verification(self):
        result = self.cli(
            "verify_snapshot.py", "--snapshot-dir", self.dest, check=False
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("0 active", result.stderr)
        self.assertEqual(self.catalog()[0]["status"], "empty")

    def test_history_and_metadata_cannot_satisfy_min_files(self):
        history = self.dest / "history" / "v1"
        history.mkdir(parents=True)
        (history / "old.md").write_text("archived")
        (self.dest / "catalog.json").write_text("{}")
        args = ["verify_snapshot.py", "--snapshot-dir", self.dest]
        self.assertNotEqual(self.cli(*args, check=False).returncode, 0)
        (self.dest / "guide").mkdir()
        (self.dest / "guide" / "api.rst").write_text("current")
        self.assertNotEqual(
            self.cli(*args, "--min-files", "2", check=False).returncode, 0
        )
        counts = json.loads(self.cli(*args).stdout)
        self.assertEqual(counts["active_file_count"], 1)
        self.assertEqual(counts["history_file_count"], 1)
        self.assertEqual(counts["metadata_file_count"], 2)
        self.assertEqual(counts["file_count"], 4)

    def test_real_dry_run_is_excluded_from_catalog(self):
        self.exporter()
        (self.dest / "guide.md").write_text("old docs")
        self.cli("refresh_snapshot.py", "--snapshot-dir", self.dest, "--dry-run")
        self.assertEqual([e["path"] for e in self.catalog()], [str(self.dest)])
        self.assertEqual((self.dest / "guide.md").read_text(), "old docs")

    def test_catalog_ignores_staging_and_backups_at_both_depths(self):
        nested = self.docs / "fixture"
        for parent in (self.docs, nested):
            for name in (
                ".current.refresh-backup",
                ".doc-source-mirror-git-abc",
                ".doc-source-mirror-refresh-xyz",
            ):
                ignored = parent / name
                ignored.mkdir(parents=True)
                (ignored / "manifest.json").write_text("incomplete")
        canonical = nested / "v2"
        canonical.mkdir()
        (canonical / "manifest.json").write_text(json.dumps(self.manifest))
        (canonical / "intro.md").write_text("current")
        self.assertCountEqual(
            [e["path"] for e in self.catalog()], [str(self.dest), str(canonical)]
        )

    def test_progress_does_not_pollute_refresh_json(self):
        self.exporter()
        run = self.cli("refresh_snapshot.py", "--snapshot-dir", self.dest)
        self.assertIn("Exported one page", run.stderr)
        self.assertEqual(json.loads(run.stdout)["snapshot_dir"], str(self.dest))
        self.assertEqual((self.dest / "guide.md").read_text(), "new docs")

    def test_staged_metadata_cannot_replace_good_snapshot(self):
        self.exporter("manifest.json")
        (self.dest / "guide.md").write_text("old docs")
        result = self.cli(
            "refresh_snapshot.py", "--snapshot-dir", self.dest, check=False
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.dest / "guide.md").read_text(), "old docs")

    def test_git_import_and_refresh_preserve_markdown_and_emit_json(self):
        source = self.root / "upstream"
        source.mkdir()

        def git(*args):
            subprocess.run(
                [
                    "git",
                    "-C",
                    source,
                    "-c",
                    "core.hooksPath=/dev/null",
                    "-c",
                    "commit.gpgSign=false",
                    "-c",
                    "user.name=Fixture",
                    "-c",
                    "user.email=fixture@example.test",
                    *args,
                ],
                check=True,
                capture_output=True,
            )

        git("init", "-q")
        guide = source / "guide.md"
        guide.write_text("# First\n\n```sh\necho hello\n```\n")
        git("add", "guide.md")
        git("commit", "-qm", "Initial")
        git("tag", "v1")
        imported = self.cli(
            "import_git_snapshot.py",
            "--repo",
            source,
            "--ref",
            "v1",
            "--dest",
            self.dest,
            "--replace",
            "--name",
            "fixture",
            "--kind",
            "project-dependency",
            "--installed-version",
            "1",
        )
        self.assertEqual(json.loads(imported.stdout)["selected_ref"], "v1")
        self.assertEqual((self.dest / "guide.md").read_bytes(), guide.read_bytes())
        guide.write_text("# Second\n\n```sh\necho migrated\n```\n")
        git("commit", "-qam", "Upgrade")
        git("tag", "v2")
        updated = self.cli(
            "refresh_snapshot.py",
            "--snapshot-dir",
            self.dest,
            "--selected-ref",
            "v2",
            "--installed-version",
            "2",
        )
        self.assertEqual(json.loads(updated.stdout)["selected_ref"], "v2")
        self.assertEqual((self.dest / "guide.md").read_bytes(), guide.read_bytes())
        self.cli(
            "verify_snapshot.py",
            "--snapshot-dir",
            self.dest,
            "--expect-installed-version",
            "2",
            "--expect-selected-ref",
            "v2",
        )
