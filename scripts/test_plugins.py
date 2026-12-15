"""Mutation tests for the repository's marketplace and batch installer."""

import io
import json
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from plugins import ROOT, install, validate


class ValidationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for filename in [
            "README.md",
            "AGENTS.md",
            "mise.toml",
            ".oxfmtrc.json",
            ".gitattributes",
            ".gitignore",
            ".rumdl.toml",
            "ruff.toml",
        ]:
            shutil.copyfile(ROOT / filename, self.root / filename)
        for folder in ["plugins", ".agents/plugins"]:
            shutil.copytree(ROOT / folder, self.root / folder)
        self.market = self.root / ".agents/plugins/marketplace.json"

    def test_listing(self):
        doc = json.loads(self.market.read_text())
        doc["plugins"].append(doc["plugins"][0])
        self.market.write_text(json.dumps(doc))
        with self.assertRaisesRegex(ValueError, "duplicate plugin"):
            validate(self.root)
        doc["plugins"].pop()
        doc["plugins"].pop()
        self.market.write_text(json.dumps(doc))
        with self.assertRaisesRegex(ValueError, "unlisted plugin"):
            validate(self.root)

    def test_wrong_source(self):
        doc = json.loads(self.market.read_text())
        doc["plugins"][0]["source"]["path"] = "./plugins/other"
        self.market.write_text(json.dumps(doc))
        with self.assertRaisesRegex(ValueError, "incorrect source"):
            validate(self.root)

    def test_manifest(self):
        manifest = self.root / "plugins/git/plugin.json"
        doc = json.loads(manifest.read_text())
        for field in ("version", "name"):
            with self.subTest(field=field):
                manifest.write_text(json.dumps({**doc, field: "wrong"}))
                with self.assertRaisesRegex(ValueError, field):
                    validate(self.root)

    def test_collision(self):
        shutil.copytree(
            self.root / "plugins/github/skills/gh",
            self.root / "plugins/gitlab/skills/gh",
        )
        with self.assertRaisesRegex(ValueError, "already provided"):
            validate(self.root)

    def test_stale_prompt(self):
        interface = self.root / "plugins/github/skills/gh/agents/openai.yaml"
        interface.write_text(interface.read_text().replace("$github:gh", "$old:github"))
        with self.assertRaisesRegex(ValueError, "incorrect default prompt"):
            validate(self.root)

    def test_stale_reference(self):
        readme = self.root / "plugins/odoo/README.md"
        readme.write_text("Use $odoo:missing")
        with self.assertRaisesRegex(ValueError, "unknown skill"):
            validate(self.root)

    def test_inventory_must_match_the_marketplace(self):
        readme = self.root / "README.md"
        readme.write_text(readme.read_text().replace("github:gh", "github:github"))
        with self.assertRaisesRegex(ValueError, "README inventory"):
            validate(self.root)

    def test_renamed_skill(self):
        path = self.root / "plugins/gitlab/skills/gitlab-ci/SKILL.md"
        path.write_text(
            path.read_text().replace("name: gitlab-ci", "name: gitlab-ci-skill")
        )
        with self.assertRaisesRegex(ValueError, "skill name mismatch"):
            validate(self.root)


class InstallTests(unittest.TestCase):
    @patch("plugins.subprocess")
    def test_preview_and_invalid_input_never_run_codex(self, process):
        output = io.StringIO()
        with redirect_stdout(output):
            install({"git": "0.1.0"}, ["git", "git"], False)
        self.assertEqual(output.getvalue(), "codex plugin add git@j3m5-skills\n")
        with self.assertRaisesRegex(ValueError, "unknown plugins"):
            install({"git": "0.1.0"}, ["git", "missing"], True)
        self.assertFalse(process.mock_calls)

    @patch("plugins.subprocess")
    def test_skip_disabled_and_match_full_marketplace_id(self, process):
        process.check_output.return_value = json.dumps(
            {
                "installed": [
                    {"pluginId": "git@j3m5-skills", "enabled": False},
                    {"pluginId": "github@another", "enabled": True},
                ]
            }
        )
        with redirect_stdout(io.StringIO()):
            install(
                {"git": "0.1.0", "github": "0.1.0"}, ["git", "github", "github"], True
            )
        process.run.assert_called_once_with(
            ["codex", "plugin", "add", "github@j3m5-skills"], check=True
        )


if __name__ == "__main__":
    unittest.main()
