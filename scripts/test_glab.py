"""Verify the glab skill's CLI assumptions against an isolated loopback API."""

import json
import os
import shutil
import subprocess
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

GLAB = os.environ.get("GLAB_BIN") or shutil.which("glab")
HOST = "gitlab.example.test"
ENDPOINT = "projects/42/issues"


class API(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        self.server.requests.append((self.command, urlsplit(self.path), body))
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b"[]")

    do_POST = do_GET


@unittest.skipUnless(GLAB, "glab required")
class GlabTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.env = {
            "HOME": temp.name,
            "PATH": os.defpath,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GLAB_CHECK_UPDATE": "false",
            "GLAB_SEND_TELEMETRY": "false",
            "GITLAB_HOST": HOST,
            "GITLAB_TOKEN": "fixture",
        }

    def glab(self, *args):
        return subprocess.check_output(
            [GLAB, *args], cwd=self.home, env=self.env, text=True, timeout=10
        )

    def test_local_reference(self):
        self.assertIn("name: glab", self.glab("skills", "get", "glab"))
        help_text = self.glab("mr", "create", "--help")
        self.assertIn("--fill", help_text)
        self.assertIn("--push=false", help_text)

    def test_api_fields(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), API) as server:
            config = self.home / ".config/glab-cli/config.yml"
            config.parent.mkdir(parents=True)
            config.touch(mode=0o600)
            config.write_text(
                f"hosts:\n  {HOST}:\n    api_host: 127.0.0.1:{server.server_port}\n"
                "    api_protocol: http\n"
            )
            (self.home / "demo").write_text("sample")
            server.requests = []
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                api = ("api", "--hostname", HOST, ENDPOINT)
                self.glab(*api, "--method", "GET", "--raw-field", "search=@demo")
                self.glab(
                    *api,
                    "--field",
                    "count=3",
                    "--raw-field",
                    "label=3",
                    "--field",
                    "description=@demo",
                )
            finally:
                server.shutdown()

        read, write = server.requests
        self.assertEqual((read[0], write[0]), ("GET", "POST"))
        for _, url, _ in server.requests:
            self.assertEqual(url.path, f"/api/v4/{ENDPOINT}")
        self.assertEqual(parse_qs(read[1].query), {"search": ["@demo"]})
        self.assertEqual(
            json.loads(write[2]), {"count": 3, "label": "3", "description": "sample"}
        )


if __name__ == "__main__":
    unittest.main()
