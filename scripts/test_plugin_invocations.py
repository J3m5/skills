"""Test the installed marketplace plugin, using only an isolated local Responses stub."""

import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PLUGIN = "engineering-skills"
EXPLICIT = {"modern-web-guidance"}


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
        installed = json.loads(
            cls.codex("plugin", "add", PLUGIN + "@j3m5-skills", "--json")
        )
        cls.path = Path(installed["installedPath"])
        cls.bodies = {
            f.parent.name: f.read_text().split("---\n", 2)[-1].strip()[:90]
            for f in (REPO / "plugins" / PLUGIN / "skills").glob("*/SKILL.md")
        }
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

    def test_catalog(self):
        self.assertEqual(
            {p.parent.name for p in (self.path / "skills").glob("*/SKILL.md")},
            set(self.bodies),
        )
        prompt = self.invoke("Build a confirmation dialog")
        self.assertEqual(self.loaded, [])
        names = re.findall(
            r"^- engineering-skills:([^:]+): \(file:", prompt, re.MULTILINE
        )
        self.assertCountEqual(names, set(self.bodies) - EXPLICIT)

    def test_explicit_invocations(self):
        for name in sorted(self.bodies):
            with self.subTest(skill=name):
                config = self.path / "skills" / name / "agents/openai.yaml"
                prompt = f"${PLUGIN}:{name} Check this example"
                if config.exists():
                    match = re.search(
                        r"^  default_prompt: (.+)$", config.read_text(), re.MULTILINE
                    )
                    if match:
                        prompt = match[1].strip('"')
                self.invoke(prompt)
                self.assertEqual(self.loaded, [name])

    def test_picker(self):
        for name in sorted(EXPLICIT):
            with self.subTest(skill=name):
                path = self.path / "skills" / name / "SKILL.md"
                self.invoke(f"[${name}]({path})")
                self.assertEqual(self.loaded, [name])

    def test_glab_catalog(self):
        skill = self.path / "skills/glab/SKILL.md"
        self.assertLessEqual(len(skill.read_text().split()), 150)
        prompt = self.invoke("Inspect merge request !42")
        self.assertIn(f"- {PLUGIN}:glab: (file:", prompt)
        self.assertEqual(self.loaded, [])
        self.invoke(f"${PLUGIN}:glab Inspect merge request !42")
        self.assertEqual(self.loaded, ["glab"])

    def test_project_only_glab(self):
        config = Path(self.env["CODEX_HOME"]) / "config.toml"
        original = config.read_text()
        self.addCleanup(config.write_text, original)
        config.write_text(
            original + f'\n[[skills.config]]\nname = "{PLUGIN}:glab"\nenabled = false\n'
        )
        with tempfile.TemporaryDirectory(dir=self.env["HOME"]) as tmp:
            project = Path(tmp) / "gitlab"
            skills = project / ".agents/skills"
            skills.mkdir(parents=True)
            (skills / "glab").symlink_to(REPO / "plugins" / PLUGIN / "skills/glab")
            for cwd in (project, self.project):
                with self.subTest(cwd=cwd):
                    prompt = self.invoke("Check this project", cwd=cwd)
                    self.assertNotIn(f"- {PLUGIN}:glab:", prompt)
                    self.assertIn(f"- {PLUGIN}:git-core:", prompt)
                    self.assertEqual(
                        prompt.count("- glab: (file:"), int(cwd == project)
                    )
                    self.assertEqual(self.loaded, [])
            self.invoke("$glab Inspect merge request !42", cwd=project)
            self.assertEqual(self.loaded, ["glab"])


if __name__ == "__main__":
    unittest.main()
