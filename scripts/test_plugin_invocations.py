"""Test the installed marketplace plugins, using only an isolated local Responses stub."""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
EXPECTED = {
    "git": ["git-core"],
    "github": ["gh"],
    "gitlab": ["glab", "gitlab-ci"],
    "docs": ["doc-grounding", "documentation-policy"],
    "auth": ["interactive-authentication"],
    "testing": ["test-engineering"],
    "tooling": [
        "mise",
        "mise-bootstrap",
        "mise-scaffolding",
        "hk",
        "arbitre",
        "dev-environment",
    ],
    "herdr": ["herdr-core", "herdr-desktop"],
    "browser": ["browser-use", "playwright-cli"],
    "web": ["modern-web-guidance"],
    "valibot": ["valibot"],
    "writing": ["write-and-publish"],
    "odoo": ["odoo-guidelines", "odoo-review", "odoo-security", "odoo-web-guidelines"],
}
EXPLICIT = {"web:modern-web-guidance"}


class LocalModel(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_POST(self):
        raw = self.rfile.read(int(self.headers["Content-Length"]))
        if self.headers.get("Content-Encoding") == "zstd":
            from compression import zstd

            raw = zstd.decompress(raw)
        self.server.inputs.append(json.loads(raw)["input"])
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for event in ("created", "completed"):
            payload = {
                "type": "response." + event,
                "response": {"id": "resp_fixture", "status": event, "output": []},
            }
            self.wfile.write(f"data: {json.dumps(payload)}\n\n".encode())


class PluginTests(unittest.TestCase):
    @classmethod
    def codex(cls, *args):
        return subprocess.check_output(
            [cls.cli, *args],
            cwd=cls.project,
            env=cls.env,
            stdin=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            timeout=40,
            text=True,
        )

    @classmethod
    def setUpClass(cls):
        cls.cli = shutil.which("codex")
        if not cls.cli:
            raise RuntimeError("Install Codex CLI to run plugin-test")
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        home = Path(temp.name)
        cls.project = home / "project"
        cls.project.mkdir()
        (home / ".codex").mkdir()
        cls.env = {
            "HOME": str(home),
            "CODEX_HOME": str(home / ".codex"),
            "PATH": os.defpath,
            "TMPDIR": str(home),
        }
        cls.codex("plugin", "marketplace", "add", str(REPO))
        cls.env["PATH"] = os.pathsep.join([str(Path(cls.cli).parent), os.defpath])
        cls.install(*EXPECTED)
        cls.paths = {}
        cls.bodies = {}
        for plugin, names in EXPECTED.items():
            source = REPO / "plugins" / plugin
            version = json.loads((source / "plugin.json").read_text())["version"]
            installed = home / ".codex/plugins/cache/j3m5-skills" / plugin / version
            for name in names:
                key = f"{plugin}:{name}"
                cls.paths[key] = installed / "skills" / name
                file = source / "skills" / name / "SKILL.md"
                cls.bodies[key] = file.read_text().split("---\n", 2)[-1].strip()[:90]
        cls.stub = ThreadingHTTPServer(("127.0.0.1", 0), LocalModel)
        cls.stub.inputs = []
        cls.addClassCleanup(cls.stub.server_close)
        threading.Thread(target=cls.stub.serve_forever, daemon=True).start()
        cls.addClassCleanup(cls.stub.shutdown)

    def invoke(self, prompt, *, cwd=None):
        self.stub.inputs.clear()
        self.codex(
            "exec",
            "--cd",
            str(cwd or self.project),
            "--ephemeral",
            "--skip-git-repo-check",
            "-m",
            "gpt-5.4",
            "-c",
            'model_provider="fixture"',
            "-c",
            'model_providers.fixture.name="Fixture"',
            "-c",
            'model_providers.fixture.wire_api="responses"',
            "-c",
            f'model_providers.fixture.base_url="http://127.0.0.1:{self.stub.server_port}/v1"',
            "-c",
            "model_providers.fixture.request_max_retries=0",
            "-c",
            "model_providers.fixture.stream_max_retries=0",
            prompt,
        )
        self.assertEqual(len(self.stub.inputs), 1)
        texts = [
            block.get("text", "")
            for item in self.stub.inputs[0]
            for block in item.get("content", [])
            if isinstance(block, dict)
        ]
        self.loaded = [
            name
            for name, excerpt in self.bodies.items()
            for text in texts
            if excerpt in text
        ]
        return "\n".join(texts)

    @classmethod
    def install(cls, *names):
        return subprocess.check_output(
            [
                sys.executable,
                "-B",
                str(REPO / "scripts/plugins.py"),
                "install",
                "--apply",
                *names,
            ],
            cwd=cls.project,
            env=cls.env,
            stderr=subprocess.PIPE,
            timeout=60,
            text=True,
        )

    def catalog(self, cwd):
        prompt = self.invoke("Check this project", cwd=cwd)
        self.assertEqual(self.loaded, [])
        return re.findall(r"^- ([\w-]+:[\w-]+): \(file:", prompt, re.MULTILINE)

    def test_catalog(self):
        for plugin, names in EXPECTED.items():
            with self.subTest(plugin=plugin):
                folder = self.paths[f"{plugin}:{names[0]}"].parent
                self.assertCountEqual(
                    [p.parent.name for p in folder.glob("*/SKILL.md")], names
                )
        self.assertCountEqual(self.catalog(self.project), self.bodies.keys() - EXPLICIT)
        self.assertLessEqual(
            len((self.paths["gitlab:glab"] / "SKILL.md").read_text().split()), 150
        )

    def test_installed_playwright_guides(self):
        testing = self.paths["testing:test-engineering"]
        browser = self.paths["browser:playwright-cli"]
        for folder, guide in (
            (testing, "references/playwright.md"),
            (browser, "references/playwright-tests.md"),
        ):
            with self.subTest(guide=guide):
                entry = (folder / "SKILL.md").read_text()
                self.assertIn(f"]({guide})", entry)
                self.assertTrue((folder / guide).is_file())
                for link in re.findall(r"\]\(([^ )#]+)", entry):
                    if "://" not in link:
                        self.assertTrue(
                            (folder / link).resolve().is_relative_to(folder.resolve())
                        )
        self.assertFalse((browser / "suite-design.md").exists())

    def test_installed_tooling_guides(self):
        # Follow the same relative links an agent gets in the installed plugin.
        root = self.paths["tooling:mise"].parent.resolve()
        source = REPO / "plugins/tooling/skills"
        pending = [
            self.paths[f"tooling:{name}"] / "SKILL.md" for name in EXPECTED["tooling"]
        ]
        seen = set()
        while pending:
            guide = pending.pop().resolve()
            if guide in seen:
                continue
            seen.add(guide)
            relative = guide.relative_to(root)
            with self.subTest(guide=relative):
                self.assertEqual(guide.read_bytes(), (source / relative).read_bytes())
                for link in re.findall(r"\]\(([^ )#]+)", guide.read_text()):
                    if "://" not in link and link.endswith(".md"):
                        pending.append(guide.parent / link)

    def test_installed_odoo_guides(self):
        # Resolve links from the installed skills, without the source checkout.
        routes = {
            "odoo-guidelines": {"migrations", "payments", "concurrency", "pos"},
            "odoo-review": {"migrations", "payments", "concurrency", "pos"},
            "odoo-security": {"payments", "concurrency"},
            "odoo-web-guidelines": {"pos"},
        }
        for skill, guides in routes.items():
            folder = self.paths[f"odoo:{skill}"]
            links = re.findall(r"\]\(([^ )#]+)", (folder / "SKILL.md").read_text())
            targets = {(folder / link).resolve() for link in links if "://" not in link}
            for guide in guides:
                with self.subTest(skill=skill, guide=guide):
                    path = Path("references") / f"{guide}.md"
                    installed = folder.parents[1] / path
                    self.assertIn(installed.resolve(), targets)
                    self.assertTrue(
                        installed.resolve().is_relative_to(folder.parents[1].resolve())
                    )
                    self.assertEqual(
                        installed.read_bytes(),
                        (REPO / "plugins/odoo" / path).read_bytes(),
                    )

    def test_explicit_invocations(self):
        for key, path in self.paths.items():
            with self.subTest(skill=key):
                prompt = f"${key} Check this example"
                interface = path / "agents/openai.yaml"
                if interface.exists():
                    prompt = (
                        yaml.safe_load(interface.read_text())
                        .get("interface", {})
                        .get("default_prompt", prompt)
                    )
                self.invoke(prompt)
                self.assertEqual(self.loaded, [key])

    def test_picker(self):
        for key in EXPLICIT:
            path = self.paths[key] / "SKILL.md"
            self.invoke(f"[${path.parent.name}]({path})")
            self.assertEqual(self.loaded, [key])

    def test_project_activation(self):
        config = Path(self.env["CODEX_HOME"]) / "config.toml"
        original = config.read_text()
        self.addCleanup(config.write_text, original)
        scoped = {"github", "gitlab", "valibot", "odoo"}
        profile = original
        for name in scoped:
            section = f'[plugins."{name}@j3m5-skills"]\n'
            self.assertIn(section + "enabled = true", profile)
            profile = profile.replace(
                section + "enabled = true", section + "enabled = false"
            )
        with tempfile.TemporaryDirectory(dir=self.env["HOME"]) as tmp:
            gitlab = Path(tmp) / "gitlab"
            child = gitlab / "app"
            src = gitlab / "src"
            src.mkdir(parents=True)
            github = Path(tmp) / "github"
            github_only = Path(tmp) / "github-only"
            standalone = Path(tmp) / "typescript"
            untrusted = Path(tmp) / "untrusted"
            cases = [
                (gitlab, ["gitlab", "valibot"], "trusted"),
                (child, [], "trusted"),
                (standalone, ["valibot"], "trusted"),
                (github, ["github", "odoo"], "trusted"),
                (github_only, ["github"], "trusted"),
                (untrusted, ["gitlab"], "untrusted"),
            ]
            for repo, enabled, trust in cases:
                subprocess.run(
                    ["git", "init", "-q", str(repo)], check=True, env=self.env
                )
                profile += f'\n[projects."{repo}"]\ntrust_level = "{trust}"\n'
                (repo / ".codex").mkdir()
                (repo / ".codex/config.toml").write_text(
                    "".join(
                        f'[plugins."{name}@j3m5-skills"]\nenabled = true\n'
                        for name in enabled
                    )
                )
            config.write_text(profile)
            self.install("github", "gitlab")
            self.assertEqual(config.read_text(), profile)
            for cwd, enabled in [
                (gitlab, {"gitlab", "valibot"}),
                (src, {"gitlab", "valibot"}),
                (github, {"github", "odoo"}),
                (github_only, {"github"}),
                (child, set()),
                (standalone, {"valibot"}),
                (untrusted, set()),
                (self.project, set()),
            ]:
                with self.subTest(cwd=cwd):
                    expected = [
                        key
                        for key in self.bodies.keys() - EXPLICIT
                        if key.split(":")[0] not in scoped - enabled
                    ]
                    self.assertCountEqual(self.catalog(cwd), expected)
            for skill in EXPECTED["odoo"]:
                key = f"odoo:{skill}"
                with self.subTest(skill=key):
                    self.invoke(f"${key} Check this addon", cwd=github)
                    self.assertEqual(self.loaded, [key])
                    self.invoke(f"${key} Check this addon", cwd=github_only)
                    self.assertEqual(self.loaded, [])
            self.invoke("$valibot:valibot Check the schema", cwd=standalone)
            self.assertEqual(self.loaded, ["valibot:valibot"])
            self.invoke("$gitlab:glab Inspect merge request !42", cwd=gitlab)
            self.assertEqual(self.loaded, ["gitlab:glab"])


if __name__ == "__main__":
    unittest.main()
