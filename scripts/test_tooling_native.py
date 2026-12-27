"""Opt-in native mise checks in a fresh Bubblewrap namespace."""

import json
import os
import subprocess
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

# Synthetic metadata only. No package tarballs or remote accounts.
RELEASES = {"v1.0.0": "a" * 40, "v1.0.1": "b" * 40, "v1.1.0": "c" * 40}


class Registry(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        path = unquote(urlsplit(self.path).path)
        self.server.requests.append(path)
        if path == "/demo-lib":
            versions = ["1.0.0", "1.1.0", "2.0.0"]
            return self.reply(
                {
                    "name": "demo-lib",
                    "dist-tags": {"latest": versions[-1]},
                    "versions": {
                        v: {
                            "name": "demo-lib",
                            "version": v,
                            "dist": {
                                "tarball": f"http://127.0.0.1:{self.server.server_port}/{v}.tgz",
                                "shasum": "0" * 40,
                            },
                        }
                        for v in versions
                    },
                    "time": {v: "2020-01-01T00:00:00.000Z" for v in versions},
                }
            )
        endpoint = path.removeprefix("/api/v3/repos/team/guides/")
        if endpoint.startswith("releases"):
            releases = [
                {
                    "tag_name": tag,
                    "draft": False,
                    "prerelease": False,
                    "created_at": "2020-01-01T00:00:00Z",
                    "published_at": "2020-01-01T00:00:00Z",
                    "assets": [],
                }
                for tag in self.server.tags
            ]
            if endpoint == "releases":
                return self.reply(releases)
            for release in releases:
                if endpoint in (
                    "releases/latest",
                    "releases/tags/" + release["tag_name"],
                ):
                    return self.reply(release)
        if endpoint.startswith("commits/refs/tags/"):
            tag = endpoint.split("/")[-1]
            if tag in self.server.tags:
                return self.reply(RELEASES[tag])
        if endpoint == "contents/skills":
            return self.reply([{"name": "demo", "type": "dir"}])
        if endpoint == "contents/skills/demo":
            return self.reply([{"name": "SKILL.md", "type": "file"}])
        if endpoint == "contents/skills/demo/SKILL.md":
            for tag, commit in RELEASES.items():
                if commit in self.path:
                    return self.reply(
                        f"---\nname: demo\ndescription: Example\n---\n{tag}\n"
                    )
        self.send_error(404)

    def reply(self, body):
        data = (body if isinstance(body, str) else json.dumps(body)).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


class Native(unittest.TestCase):
    def setUp(self):
        if Path.cwd() != Path("/work") or Path.home() != Path("/private"):
            self.fail("Use mise run --raw tooling:native")
        temp = tempfile.TemporaryDirectory(dir="/work")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.project = self.root / "project"
        self.project.mkdir()
        self.env = dict(os.environ, HOME=str(self.root / "home"), MISE_EXPERIMENTAL="1")
        Path(self.env["HOME"]).mkdir(mode=0o700)
        subprocess.run(
            ["git", "init", "-q", "-b", "main"],
            cwd=self.project,
            env=self.env,
            check=True,
            timeout=10,
        )

    def registry(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), Registry)
        server.tags = ["v1.0.0"]
        server.requests = []
        self.addCleanup(server.server_close)
        thread = threading.Thread(
            target=server.serve_forever, args=(0.05,), daemon=True
        )
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.shutdown)
        url = f"http://127.0.0.1:{server.server_port}/"
        self.env.update(
            NPM_CONFIG_REGISTRY=url,
            MISE_GITHUB_ENTERPRISE_HOSTS="git.example.com",
            MISE_USE_VERSIONS_HOST="0",
            MISE_URL_REPLACEMENTS=json.dumps({"https://git.example.com/": url}),
        )
        return server

    def mise(self, *args, fail=False):
        result = subprocess.run(
            ["mise", *args],
            check=False,
            cwd=self.project,
            env=self.env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=25,
        )
        self.assertEqual(
            result.returncode == 0, not fail, result.stderr + result.stdout
        )
        return result.stderr if fail else result.stdout

    def test_dependency_plan_lock_and_bump(self):
        server = self.registry()
        manifest = self.project / "package.json"
        lock = self.project / "package-lock.json"
        package = {
            "name": "demo",
            "version": "1.0.0",
            "dependencies": {"demo-lib": "^1.0.0"},
            "scripts": {"postinstall": "touch ran"},
        }
        manifest.write_text(json.dumps(package))
        lock.write_text(
            json.dumps(
                {
                    "name": "demo",
                    "version": "1.0.0",
                    "lockfileVersion": 3,
                    "packages": {
                        "": package,
                        "node_modules/demo-lib": {"version": "1.0.0"},
                    },
                }
            )
        )
        original = manifest.read_bytes(), lock.read_bytes()
        cmd = ("deps", "upgrade", "npm")
        preview = (*cmd, "--bump", "--dry-run", "--json")
        self.env["MISE_EXPERIMENTAL"] = "0"
        self.assertIn("experimental", self.mise(*preview, fail=True))
        self.env["MISE_EXPERIMENTAL"] = "1"
        self.assertIn("package-lock.json", self.mise(*cmd, "--dry-run"))
        self.assertIn("--bump", self.mise(*cmd, "--dry-run", "--json", fail=True))
        self.assertEqual(
            json.loads(self.mise(*preview)),
            [
                {
                    "path": "package.json",
                    "name": "demo-lib",
                    "from": "^1.0.0",
                    "to": "^2.0.0",
                    "breaking": True,
                }
            ],
        )
        self.assertEqual((manifest.read_bytes(), lock.read_bytes()), original)
        self.assertIn("/demo-lib", server.requests)

        def resolved():
            entries = json.loads(lock.read_bytes())["packages"]
            self.assertEqual(entries[""]["dependencies"], package["dependencies"])
            return entries["node_modules/demo-lib"]["version"]

        self.mise(*cmd)
        self.assertEqual(manifest.read_bytes(), original[0])
        self.assertEqual(resolved(), "1.1.0")
        self.mise(*cmd, "--bump")
        package["dependencies"]["demo-lib"] = "^2.0.0"
        self.assertEqual(json.loads(manifest.read_bytes()), package)
        self.assertEqual(resolved(), "2.0.0")
        self.assertEqual(json.loads(self.mise(*preview)), [])
        self.assertFalse((self.project / "node_modules").exists())
        self.assertFalse((self.project / "ran").exists())

    def test_skill_release_and_relink(self):
        server = self.registry()
        config = self.project / "mise.toml"
        lock = self.project / "mise.lock"
        guide = self.project / ".agents/skills/demo/SKILL.md"
        original = '[skills.demo]\nsource = "github:git.example.com/team/guides"\nversion = "1.0" # keep me\n'
        config.write_text(original)
        self.mise("lock")
        self.assertIn(RELEASES["v1.0.0"], lock.read_text())
        self.mise("install")
        self.mise("skills", "sync")
        self.assertIn("v1.0.0", guide.read_text())
        self.assertTrue(guide.parent.is_symlink())

        # Model a fresh release listing without relying on cache expiry.
        server.tags = list(reversed(RELEASES))
        self.env["MISE_CACHE_DIR"] = str(self.root / "new-cache")
        upgrade = ("skills", "upgrade")
        self.mise(*upgrade)
        self.assertEqual(config.read_text(), original)
        self.assertIn(RELEASES["v1.0.1"], lock.read_text())
        self.assertIn("v1.0.0", guide.read_text())
        self.mise("skills", "sync")
        self.assertIn("v1.0.1", guide.read_text())
        before = lock.read_bytes()
        self.assertIn("1.0 -> 1.1", self.mise(*upgrade, "--bump", "--dry-run"))
        self.assertEqual((config.read_text(), lock.read_bytes()), (original, before))
        self.mise(*upgrade, "--bump")
        self.assertEqual(config.read_text(), original.replace("1.0", "1.1"))
        self.assertIn(RELEASES["v1.1.0"], lock.read_text())
        self.assertIn("v1.0.1", guide.read_text())
        self.mise("skills", "sync")
        self.assertIn("v1.1.0", guide.read_text())

    def test_skill_ownership_instructions_and_builtin(self):
        guide = self.project / "sample"
        guide.mkdir()
        (guide / "SKILL.md").write_text(
            "---\nname: sample\ndescription: Example\n---\nExample\n"
        )
        config = self.project / "mise.toml"
        config.write_text(
            '[skills]\nsample = { source = "path:./sample" }\nlocal = { source = "path:./sample" }\nfolder = { source = "path:./sample" }\n'
        )
        self.env["MISE_EXPERIMENTAL"] = "0"
        self.assertNotIn(
            "sample",
            [r["name"] for r in json.loads(self.mise("skills", "ls", "--json"))],
        )
        self.env["MISE_EXPERIMENTAL"] = "1"
        rows = json.loads(self.mise("skills", "ls", "--json"))
        (builtin,) = [item for item in rows if item["name"] == "mise"]
        self.assertEqual(builtin["tool"], "mise")
        self.assertEqual(builtin["version"], self.mise("--version").split()[0])
        path = Path(builtin["path"]).resolve()
        self.assertTrue(path.is_relative_to(self.root / "home"))
        self.assertIn("name: mise", (path / "SKILL.md").read_text())
        links = self.project / ".agents/skills"
        folder = links / "folder"
        folder.mkdir(parents=True)
        (folder / "mine").write_text("keep")
        (links / "local").symlink_to("../../mine")
        (self.project / "mine").mkdir()
        agents = self.project / "AGENTS.md"
        agents.write_text("# Local policy\n")
        sync = ("skills", "sync", "--agents-md")
        self.mise(*sync)
        self.assertEqual((links / "sample").resolve(), guide)
        self.assertFalse((links / "mise").is_symlink())
        record = json.loads((links / ".mise-skills.json").read_text())
        self.assertEqual(set(record["links"]), {"sample"})
        edited = agents.read_text()
        self.assertTrue(edited.startswith("# Local policy"))
        self.assertEqual(edited.count("mise status"), 1)
        self.mise(*sync)
        self.assertEqual(agents.read_text(), edited)
        config.write_text("")
        self.mise("skills", "sync", "--prune")
        self.assertFalse((links / "sample").is_symlink())
        self.assertEqual((folder / "mine").read_text(), "keep")
        self.assertEqual((links / "local").readlink(), Path("../../mine"))
        self.assertEqual(agents.read_text(), edited)
        shared = self.root / "shared"
        agents.rename(shared)
        shared.write_text("external policy")
        agents.symlink_to(shared)
        self.assertIn("AGENTS.md links to", self.mise(*sync, fail=True))
        self.assertEqual(agents.readlink(), shared)
        self.assertEqual(shared.read_text(), "external policy")

    def test_flake_selection_and_cold_offline_refusal(self):
        self.env.update(MISE_OFFLINE="1", MISE_NIX_ROOT="/private/nx")
        (self.project / "flake.nix").write_text(
            "{ outputs = { self }: { devShells.x86_64-linux.default = derivation { "
            'name = "probe"; system = "x86_64-linux"; builder = "/bin/bash"; }; }; }'
        )
        (self.project / "flake.lock").write_text(
            '{"nodes":{"root":{"inputs":{}}},"root":"root","version":7}'
        )
        (self.project / "mise.toml").write_text('[env]\nMIXED="project"\n')
        subprocess.run(
            ["git", "add", "."], cwd=self.project, env=self.env, check=True, timeout=10
        )
        attr = json.loads(self.mise("nix", "eval", "--dev-shell", "--json"))[
            "attribute"
        ]
        self.assertEqual(attr, "devShells.x86_64-linux.default")
        self.assertIn(
            "--flake=", self.mise("x", "--flake", ".#ci", "--", "true", fail=True)
        )
        self.assertIn(
            "wrong", self.mise("x", "--flake=.#wrong", "--", "true", fail=True)
        )
        self.assertIn(
            "receipt", self.mise("x", "--flake", "--", "touch", "ran", fail=True)
        )
        self.assertFalse((self.project / "ran").exists())
        self.assertEqual(
            self.mise("x", "--no-flake", "--", "printenv", "MIXED").strip(), "project"
        )


if __name__ == "__main__":
    subprocess.run(["mise", "--version"], check=True, timeout=10)
    unittest.main(verbosity=2)
