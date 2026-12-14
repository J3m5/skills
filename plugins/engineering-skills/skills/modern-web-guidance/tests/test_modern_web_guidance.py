"""Exercise the published commands on synthetic sources with a private home."""

import json
import os
import re
import shlex
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
GUIDE = (SKILL / "SKILL.md").read_text()
COMMANDS = [
    shlex.split(line)
    for line in GUIDE.splitlines()
    if line.startswith("modern-web-guidance ")
]


def executable(name):
    path = shutil.which(name)
    if path and Path(path).parent.name == "shims" and shutil.which("mise"):
        return subprocess.check_output(["mise", "which", name], text=True).strip()
    if not path:
        raise RuntimeError(f"Install {name} to run web-test")
    return path


class WebGuidanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cli = executable("modern-web-guidance")
        cls.node = executable("node")
        help_text = subprocess.check_output([cls.node, "--help"], text=True)
        cls.can_block_network = "--allow-net" in help_text

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.env = {
            "PATH": os.pathsep.join((str(Path(self.node).parent), os.defpath)),
            "HOME": str(self.root),
            "TMPDIR": str(self.root),
            "npm_config_offline": "true",
        }
        if self.can_block_network:
            self.env["NODE_OPTIONS"] = (
                "--permission --allow-fs-read=* --allow-fs-write=*"
            )

    def cli_output(self, *args):
        return subprocess.check_output(
            [self.cli, *args, "--telemetry=false"],
            env=self.env,
            cwd=self.root,
            text=True,
            timeout=30,
        )

    def test_examples_disable_telemetry(self):
        self.assertEqual(
            [cmd[1] for cmd in COMMANDS], ["search", "retrieve", "legacy-scan"]
        )
        for command in COMMANDS:
            self.assertEqual(command[-1], "--telemetry=false")
        fallback = re.search(r"`(npx [^`]+)`", GUIDE)
        self.assertIsNotNone(fallback)
        self.assertEqual(
            shlex.split(fallback[1]),
            ["npx", "--yes", "modern-web-guidance@latest", *COMMANDS[0][1:]],
        )

    def test_search_and_retrieve(self):
        results = json.loads(self.cli_output(*COMMANDS[0][1:-1]))
        self.assertIn(COMMANDS[1][2], [row["id"] for row in results])
        self.assertIn("dialog", self.guide("dialog").lower())

    def guide(self, ids):
        output = self.cli_output("retrieve", ids)
        match = re.search(r"saved to (.+?\.md) ", output)
        if not match:
            return output
        path = Path(match[1]).resolve()
        self.assertEqual(path.parent, self.root)
        return path.read_text()

    def test_multiple_guides(self):
        ids = ["dialog", "dark-mode"]
        result = self.guide(",".join(ids))
        for guide in ids:
            self.assertIn(f"Guide for {guide} ---", result)

    def test_findings_and_truncation(self):
        src = self.root / "src"
        src.mkdir()
        (src / "panel.css").write_text(
            ".panel{max-height:0;overflow:hidden;transition:max-height .3s ease}"
        )
        (src / "layout.css").write_text("body{display:grid}")
        scan = json.loads(self.cli_output(*COMMANDS[2][1:-1]))
        self.assertGreater(scan["totalFindings"], 0)
        rule = next(
            g for g in scan["guides"] if g["guideId"] == "animate-to-intrinsic-sizes"
        )["rules"][0]
        self.assertTrue(rule["verifierRubric"]["keepWhen"])
        self.assertTrue(rule["verifierRubric"]["dropWhen"])
        partial = json.loads(
            self.cli_output("legacy-scan", "src", "--json", "--max-files", "1")
        )
        self.assertTrue(partial["truncatedByMaxFiles"])
        self.assertEqual(partial["scannedFileCount"], 1)

    def test_offline(self):
        if not self.can_block_network:
            self.skipTest(
                "Node with network permissions required for offline assertion"
            )
        state = subprocess.check_output(
            [self.node, "-p", "process.permission.has('net')"],
            env=self.env,
            cwd=self.root,
            text=True,
        )
        self.assertEqual(state.strip(), "false")
        self.assertTrue(json.loads(self.cli_output("list", "--categories")))


if __name__ == "__main__":
    unittest.main()
