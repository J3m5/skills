"""Exercise the tooling guides and the repository's real hooks in disposable Git projects."""

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from urllib.request import urlopen

from tooling_cases import GUIDE, STEP, WORKFLOW, git_files, worktree_files
from tooling_fixture import example

ROOT = Path(__file__).resolve().parents[1]


def setUpModule():
    if ROOT != Path("/src") or Path.cwd() != Path("/work"):
        raise RuntimeError(
            "Run via mise run --raw tooling:git in the disposable container"
        )
    for tool in ("git", "mise", "hk", "shellcheck", "arbitre", "pitchfork"):
        subprocess.run([tool, "--version"], check=True, timeout=10)
    subprocess.run(["arbitre", "run", "--version"], check=True, timeout=10)
    subprocess.run(["arbitre", "run", "--check-sandbox"], check=True, timeout=20)


class Project(unittest.TestCase):
    def invoke(self, *args, ok=True, cwd=None):
        result = subprocess.run(
            args,
            cwd=cwd or self.repo,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=30,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode == 0, ok, result.stdout)
        return result.stdout

    def git(self, *args, ok=True):
        return self.invoke("git", *args, ok=ok).strip()

    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir="/work")
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name) / "project"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Example")
        self.git("config", "user.email", "test@example.invalid")

    def write_files(self, files):
        for name, text in files.items():
            (self.repo / name).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / name).write_text(text)


class GitIntegration(Project):
    def setUp(self):
        super().setUp()
        self.workflow = self.repo / WORKFLOW
        for name in (
            "hk.pkl",
            "hk/lib/Capability.pkl",
            "hk/marketplace.pkl",
            "scripts/check_outgoing.py",
        ):
            (self.repo / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, self.repo / name)
        builtin = example(GUIDE, '["workflows"] = Builtins.arbitre', "pkl")
        (self.repo / "hk/workflows.pkl").write_text(
            'amends "lib/Capability.pkl"\nimport "hk:/Builtins.pkl"\nchecks {\n'
            + builtin
            + "}\n"
        )
        files = git_files()
        self.valid = files[WORKFLOW]
        self.write_files(files)
        self.invoke("hk", "validate", "--deny-warnings")
        self.invoke("hk", "install", "--mise")
        self.git("add", ".")
        self.git("commit", "-qm", "test: initial workflow")
        self.initial = self.git("rev-parse", "HEAD")

    def test_partial_commit_and_repair(self):
        broken = self.valid.replace("github.event_name", "github.unknown")
        self.workflow.write_text(broken)
        self.git("add", WORKFLOW)
        self.workflow.write_text(self.valid)
        # hk --staged restricts paths but still sees the repaired working file.
        staged = self.invoke("hk", "check", "--staged")
        self.assertIn("workflows", staged)
        self.assertNotIn("undefined-property", staged)
        result = self.git("commit", "-qm", "test: invalid expression", ok=False)
        self.assertIn('"ruleId": "undefined-property"', result)
        prefix = broken.split("github.unknown", 1)[0]
        line = prefix.count("\n") + 1
        column = len(prefix.rsplit("\n", 1)[1]) + 1
        self.assertIn(f"{WORKFLOW}:{line}:{column}:", result)
        self.assertEqual(self.git("rev-parse", "HEAD"), self.initial)
        self.assertEqual(self.invoke("git", "show", ":" + WORKFLOW), broken)
        self.assertEqual(self.workflow.read_text(), self.valid)
        self.assertEqual(self.git("stash", "list"), "")
        fixed = self.valid.replace("name: Check", "name: Repaired")
        self.workflow.write_text(fixed)
        self.git("add", WORKFLOW)
        self.git("commit", "-qm", "test: repair expression")
        self.assertEqual(self.invoke("git", "show", "HEAD:" + WORKFLOW), fixed)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_usage_and_actual_job_coverage(self):
        task = ("mise", "run", "--raw", "ci")
        self.assertIn("--event", self.invoke(*task, "--help"))
        rejected = self.invoke(*task, "--event", "typo", ok=False)
        self.assertIn("Invalid choice", rejected)
        self.assertNotIn("[job]", rejected)
        self.assertFalse((self.repo / ".arbitre").exists())
        plan = self.invoke(
            "arbitre", "run", "--list", "--json", "--event", "pull_request", "ci"
        )
        [job] = json.loads(plan)[0]["jobs"]
        self.assertEqual(job["id"], "verify")
        self.assertTrue(job["selected"])
        skipped = self.invoke(*task, "--event", "pull_request")
        self.assertIn("[job] verify: skipped", skipped)
        self.assertNotIn(f"passed {self.initial}", skipped)
        self.assert_verified(self.invoke(*task), self.initial)
        self.assertEqual(self.git("status", "--porcelain"), "")
        # Arbitre may leave an ignored run directory. Check files hidden from Git.
        state = self.repo / ".arbitre"
        for path in state.rglob("*"):
            if not path.is_dir():
                self.assertEqual(path, state / ".gitignore")
                self.assertEqual(path.read_text().strip(), "*")

    def assert_verified(self, output, revision):
        self.assertIn(f"passed {revision} push verify", output)
        self.assertIn("[job] verify: success", output)

    def test_push_another_branch_and_recover(self):
        self.git("init", "-q", "--bare", "-b", "main", "../remote.git")
        self.git("remote", "add", "origin", "../remote.git")
        self.assert_verified(self.git("push", "origin", "main"), self.initial)
        self.git("switch", "-qc", "outgoing")
        broken = self.valid.replace(STEP, "exit 7")
        self.workflow.write_text(broken)
        self.git("commit", "-qam", "test: fail at runtime")
        failing = self.git("rev-parse", "HEAD")
        self.git("branch", "bad")
        self.workflow.write_text(self.valid)
        self.git("commit", "-qam", "test: restore workflow")
        repaired = self.git("rev-parse", "HEAD")
        self.git("switch", "-q", "main")
        self.workflow.write_text(broken)
        self.git("add", WORKFLOW)
        self.workflow.write_text(self.valid + "# local edit\n")
        before = self.snapshot()
        result = self.git("push", "origin", "bad:main", ok=False)
        self.assertIn(f"running at {failing}", result)
        self.assertIn("exit status 7", result)
        self.assertIn("[job] verify: failure", result)
        self.assert_remote(self.initial)
        self.assertEqual(self.snapshot(), before)
        self.assert_verified(self.git("push", "origin", "outgoing:main"), repaired)
        self.assert_remote(repaired)
        self.assertEqual(self.snapshot(), before)

    def snapshot(self):
        return (
            self.git("worktree", "list", "--porcelain"),
            self.git("write-tree"),
            self.workflow.read_bytes(),
            self.git("status", "--porcelain", "--untracked-files=all"),
            self.git("stash", "list"),
        )

    def assert_remote(self, revision):
        self.assertEqual(
            self.git("ls-remote", "origin", "refs/heads/main"),
            f"{revision}\trefs/heads/main",
        )


class ServiceIntegration(Project):
    def test_linked_services_and_recovery(self):
        main = self.repo
        peer = main.parent / "other" / main.name
        files = worktree_files()
        self.write_files(files)
        self.git("add", ".")
        self.git("commit", "-qm", "test: add dev web service")
        self.git("worktree", "add", "-qb", "peer", str(peer))
        # A local edit distinguishes responses even if the wrong checkout is served.
        (peer / "site/index.html").write_text("peer\n")
        config = main / "mise.dev.toml"

        def service(root, *args, ok=True):
            return self.invoke("mise", "-E", "dev", "daemons", *args, ok=ok, cwd=root)

        def registration():
            return {
                (item["dir"], item["namespace"])
                for item in json.loads(
                    self.invoke("pitchfork", "config", "list", "--json")
                )
            }

        def status(root):
            return json.loads(service(root, "status", "web", "--json"))

        def check(root, expected):
            current = status(root)
            record = records[root]
            self.assertEqual(current["status"], "running")
            self.assertEqual(current["id"], record["id"])
            self.assertEqual(current["active_port"], record["port"])
            self.assertGreater(current["pid"], 0)
            with urlopen(
                f"http://127.0.0.1:{current['active_port']}/", timeout=3
            ) as reply:
                self.assertEqual(reply.read().decode(), expected + "\n")
            return current["pid"]

        def start(root, ok=True):
            return service(root, "start", "web", "--if-changed", ok=ok)

        self.assertEqual(json.loads(self.invoke("mise", "daemons", "ls", "--json")), [])
        records = {}
        for root in (main, peer):
            [record] = json.loads(service(root, "ls", "--json"))
            self.assertEqual(record["source"], str(root / "mise.dev.toml"))
            self.assertEqual(record["status"], "available")
            self.assertIsNone(record["pid"])
            records[root] = record
        for key in ("id", "port", "state_dir"):
            self.assertNotEqual(records[main][key], records[peer][key])
        self.assertEqual(registration(), set())
        start(main)
        first = check(main, "original")
        start(peer)
        other = check(peer, "peer")
        self.assertNotEqual(first, other)
        self.assertEqual(
            registration(),
            {
                (str(root), record["id"].split("/")[0])
                for root, record in records.items()
            },
        )
        start(main)
        self.assertEqual(check(main, "original"), first)
        updated = files["mise.dev.toml"].replace(
            "--directory site", "--directory updated"
        )
        config.write_text(updated)
        start(main)
        second = check(main, "updated")
        self.assertNotEqual(second, first)
        self.assertEqual(check(peer, "peer"), other)

        command = next(
            line for line in updated.splitlines() if line.startswith("run =")
        )
        config.write_text(updated.replace(command, 'run = "exit 7"'))
        self.assertIn("exit code 7", start(main, ok=False))
        failure = status(main)
        self.assertEqual(failure["status"], "errored")
        self.assertIsNone(failure["pid"])
        self.assertEqual(check(peer, "peer"), other)
        config.write_text(updated)
        start(main)
        self.assertNotEqual(check(main, "updated"), second)
        service(main, "stop", "web")
        self.assertEqual(status(main)["status"], "stopped")
        self.assertEqual(check(peer, "peer"), other)
        service(peer, "stop", "web")
        self.assertEqual(status(peer)["status"], "stopped")
        self.invoke("pitchfork", "supervisor", "stop")
        self.assertEqual(config.read_text(), updated)
        for root, expected in (
            (main, " M mise.dev.toml"),
            (peer, " M site/index.html"),
        ):
            self.assertEqual(
                self.invoke("git", "status", "--porcelain", cwd=root), expected + "\n"
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
