"""Exercise the installed skills through Claude Code with a loopback Messages stub."""

import gzip
import json
import os
import shutil
import subprocess
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from test_plugin_invocations import EXPECTED, EXPLICIT, REPO


class Messages(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_POST(self):
        raw = self.rfile.read(int(self.headers["Content-Length"]))
        if self.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
        request = json.loads(raw)
        self.server.requests.append(request["messages"])
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        events = [
            (
                "message_start",
                {
                    "message": {
                        "id": "msg_fixture",
                        "type": "message",
                        "role": "assistant",
                        "model": request["model"],
                        "content": [],
                        "usage": {"input_tokens": 1, "output_tokens": 1},
                    }
                },
            ),
            (
                "content_block_start",
                {"index": 0, "content_block": {"type": "text", "text": ""}},
            ),
            (
                "content_block_delta",
                {"index": 0, "delta": {"type": "text_delta", "text": "ok"}},
            ),
            ("content_block_stop", {"index": 0}),
            (
                "message_delta",
                {
                    "delta": {"stop_reason": "end_turn", "stop_sequence": None},
                    "usage": {"output_tokens": 1},
                },
            ),
            ("message_stop", {}),
        ]
        for name, fields in events:
            payload = json.dumps({"type": name, **fields})
            self.wfile.write(f"event: {name}\ndata: {payload}\n\n".encode())


class ClaudeTests(unittest.TestCase):
    @classmethod
    def cli(cls, *args, cwd=None):
        result = subprocess.run(
            [cls.binary, *args],
            check=False,
            env=cls.env,
            cwd=cwd or cls.project,
            capture_output=True,
            stdin=subprocess.DEVNULL,
            text=True,
            timeout=45,
        )
        if result.returncode:
            raise RuntimeError(
                f"claude {args[0]} failed: {result.stderr} {result.stdout[:800]}"
            )
        return result.stdout

    @classmethod
    def setUpClass(cls):
        cls.binary = shutil.which("claude")
        if not cls.binary:
            raise RuntimeError("Install Claude Code to run claude:test")
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        home = Path(temp.name).resolve()
        cls.project = home / "project"
        cls.other = home / "unrelated"
        cls.project.mkdir()
        cls.other.mkdir()
        cls.stub = ThreadingHTTPServer(("127.0.0.1", 0), Messages)
        cls.stub.requests = []
        cls.addClassCleanup(cls.stub.server_close)
        threading.Thread(target=cls.stub.serve_forever, daemon=True).start()
        cls.addClassCleanup(cls.stub.shutdown)
        cls.env = {
            "PATH": os.defpath,
            "HOME": str(home),
            "TMPDIR": str(home),
            "CLAUDE_CONFIG_DIR": str(home / ".claude"),
            "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
            "DISABLE_AUTOUPDATER": "1",
            "ANTHROPIC_API_KEY": "fixture",
            "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{cls.stub.server_port}",
        }
        cls.cli("plugin", "validate", "--strict", str(REPO))
        cls.cli("plugin", "marketplace", "add", str(REPO))
        cls.skills = {}
        for plugin, names in EXPECTED.items():
            scope = "local" if plugin == "odoo" else "user"
            cls.cli("plugin", "install", "--scope", scope, f"{plugin}@j3m5-skills")
            for name in names:
                file = REPO / "plugins" / plugin / "skills" / name / "SKILL.md"
                cls.skills[f"{plugin}:{name}"] = (
                    file.read_text().split("---\n", 2)[2].strip()[:90]
                )

    def invoke(self, prompt, cwd=None):
        self.stub.requests.clear()
        output = self.cli(
            "-p",
            "--model",
            "claude-sonnet-4-6",
            "--no-session-persistence",
            "--verbose",
            "--output-format",
            "stream-json",
            prompt,
            cwd=cwd,
        )
        events = [json.loads(line) for line in output.splitlines()]
        init = next(e for e in events if e.get("subtype") == "init")
        self.assertTrue(
            any(e.get("type") == "result" and not e["is_error"] for e in events)
        )
        self.assertTrue(self.stub.requests)
        return set(init["slash_commands"]), json.dumps(self.stub.requests)

    def test_packages(self):
        installed = {
            p["id"]: p for p in json.loads(self.cli("plugin", "list", "--json"))
        }
        for plugin in EXPECTED:
            with self.subTest(plugin=plugin):
                source = REPO / "plugins" / plugin
                info = installed[f"{plugin}@j3m5-skills"]
                self.assertTrue(info["enabled"])
                self.assertEqual(info["scope"], "local" if plugin == "odoo" else "user")
                self.assertEqual(
                    info["version"],
                    json.loads((source / "plugin.json").read_text())["version"],
                )
                cache = Path(info["installPath"])
                for file in source.rglob("*.md"):
                    self.assertEqual(
                        (cache / file.relative_to(source)).read_bytes(),
                        file.read_bytes(),
                        file,
                    )

    def test_catalog_and_project_scope(self):
        for cwd in [self.project, self.other]:
            with self.subTest(project=cwd.name):
                commands, payload = self.invoke("Check this project", cwd)
                for key in self.skills:
                    active = cwd == self.project or not key.startswith("odoo:")
                    self.assertEqual(key in commands, active, key)
                    self.assertEqual(
                        key in payload, active and key not in EXPLICIT, key
                    )

    def test_shared_project_instructions(self):
        # Check the default startup behavior documented by documentation-policy.
        shared = "SharedInstructionMarker"
        specific = "SpecificInstructionMarker"
        for filename, body, expected in [
            (None, "", (1, 0)),
            ("CLAUDE.md", specific, (0, 1)),
            ("CLAUDE.local.md", specific, (0, 1)),
            (".claude/CLAUDE.md", specific, (0, 1)),
            ("../CLAUDE.md", specific, (0, 1)),
            ("AGENTS.override.md", specific, (1, 0)),
            ("CLAUDE.md", f"@AGENTS.md\n{specific}", (1, 1)),
            (".claude/rules/example.md", specific, (1, 1)),
        ]:
            with (
                self.subTest(file=filename, expected=expected),
                tempfile.TemporaryDirectory(dir=self.other) as folder,
            ):
                project = Path(folder) / "app"
                project.mkdir()
                (project / "AGENTS.md").write_text(shared + "\n")
                if filename:
                    path = project / filename
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(body + "\n")
                _, payload = self.invoke("Check this project", project)
                self.assertEqual(
                    (payload.count(shared), payload.count(specific)), expected
                )

    def test_invocations(self):
        for key in self.skills:
            with self.subTest(skill=key):
                _, payload = self.invoke(f"/{key} Check this example")
                loaded = [
                    name
                    for name, body in self.skills.items()
                    if json.dumps(body)[1:-1] in payload
                ]
                self.assertEqual(loaded, [key])


if __name__ == "__main__":
    unittest.main()
