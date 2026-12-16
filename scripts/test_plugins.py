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
        for folder in ["plugins", ".agents/plugins", ".claude-plugin"]:
            shutil.copytree(ROOT / folder, self.root / folder)
        self.market = self.root / ".agents/plugins/marketplace.json"

    def test_catalog_matches_source_and_regenerates(self):
        path = self.root / ".claude-plugin/marketplace.json"
        path.unlink()
        with self.assertRaisesRegex(ValueError, "marketplace:sync"):
            validate(self.root)
        validate(self.root, sync=True)
        catalog = json.loads(path.read_text())
        self.assertEqual(catalog["name"], "j3m5-skills")
        self.assertEqual(len(catalog["plugins"]), 12)
        for entry in catalog["plugins"]:
            source = self.root / "plugins" / entry["name"]
            manifest = json.loads((source / "plugin.json").read_text())
            self.assertEqual(entry["source"], "./plugins/" + manifest["name"])
            self.assertEqual(entry["version"], manifest["version"])
            self.assertEqual(entry["description"], manifest["description"])
            self.assertNotIn("extensions", entry)
        generated = path.read_bytes()
        validate(self.root, sync=True)
        self.assertEqual(path.read_bytes(), generated)

    def test_stale_catalog_requires_explicit_sync(self):
        path = self.root / ".claude-plugin/marketplace.json"
        catalog = json.loads(path.read_text())
        for field in ("version", "name", "description", "source"):
            with self.subTest(field=field):
                entry = catalog["plugins"][0]
                stale = json.dumps(
                    {
                        **catalog,
                        "plugins": [{**entry, field: "stale"}, *catalog["plugins"][1:]],
                    }
                )
                path.write_text(stale)
                with self.assertRaisesRegex(ValueError, "marketplace:sync"):
                    validate(self.root)
                self.assertEqual(path.read_text(), stale)

    def test_manifest_bump_updates_both_catalogs(self):
        manifest = self.root / "plugins/git/plugin.json"
        doc = json.loads(manifest.read_text())
        manifest.write_text(
            json.dumps({**doc, "version": "9.9.9", "description": "Example change"})
        )
        with self.assertRaisesRegex(ValueError, "marketplace:sync"):
            validate(self.root)
        validate(self.root, sync=True)
        self.assertEqual(validate(self.root)["git"], "9.9.9")

    def test_inconsistent_invocation_rules(self):
        for name, policy in [
            ("web/skills/modern-web-guidance", "disable-model-invocation: false"),
            ("github/skills/gh", "disable-model-invocation: true"),
            ("github/skills/gh", "user-invocable: false"),
        ]:
            with self.subTest(name=name, policy=policy):
                file = self.root / "plugins" / name / "SKILL.md"
                original = file.read_text()
                file.write_text(
                    original.replace("disable-model-invocation: true\n", "").replace(
                        "---\n", "---\n" + policy + "\n", 1
                    )
                )
                with self.assertRaisesRegex(ValueError, "invocation policy"):
                    validate(self.root)
                file.write_text(original)

    def test_codex_only_invocation_in_shared_skill(self):
        file = self.root / "plugins/git/skills/git-core/SKILL.md"
        file.write_text(file.read_text() + "\nUse $github:gh.\n")
        with self.assertRaisesRegex(ValueError, "Codex-only"):
            validate(self.root)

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
