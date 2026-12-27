"""Offline Harbor controls. The normal suite needs neither Docker nor Harbor."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import tooling_harbor as control
import tooling_worker as worker


def save(path, data):
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(data))


class HarborTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.stats = {
            "n_completed_trials": 2,
            "n_errored_trials": 1,
            "n_running_trials": 0,
            "n_pending_trials": 0,
            "n_cancelled_trials": 0,
            "n_retries": 0,
        }
        self.summary = {"finished_at": "done", "n_total_trials": 2, "stats": self.stats}
        self.ok = {
            "task_name": "label-ok",
            "trial_name": "ok",
            "finished_at": "done",
            "agent_info": {"name": "supervised-label"},
            "agent_result": {"metadata": {"terminal": "completed"}},
            "exception_info": None,
            "reward_valid": True,
            "verifier": {"finished_at": "done"},
            "verifier_result": {"rewards": {"reward": 1.0}},
        }
        self.interrupt = dict(
            self.ok,
            task_name="label-interrupt",
            trial_name="interrupt",
            agent_result={"metadata": {"terminal": "interrupted"}},
            exception_info={"exception_type": "TurnInterrupted"},
            reward_valid=False,
            verifier=None,
            verifier_result=None,
        )

    def check_batch(self, expected, *args):
        save(self.root / "result.json", self.summary)
        for record in [self.ok, self.interrupt]:
            if record:
                save(self.root / record["trial_name"] / "result.json", record)
        result = subprocess.run(
            [sys.executable, "-B", control.__file__, "check", self.root, *args],
            capture_output=True,
            check=False,
            text=True,
        )
        self.assertEqual(result.returncode, expected, result.stderr)
        return json.loads(result.stdout)

    def test_control_uses_same_prompt_and_disables_grading_on_interruption(self):
        destination = self.root / "control"
        control.prepare(destination)
        with self.assertRaises(FileExistsError):
            control.prepare(destination)
        cfg = json.loads((destination / "control.json").read_text())
        self.assertEqual(cfg["retry"]["max_retries"], 0)
        self.assertFalse(any(cfg["override_error_policy"]["TurnInterrupted"].values()))
        for task in ("label-ok", "label-interrupt"):
            case = destination / "tasks" / task
            self.assertEqual(
                (case / "instruction.md").read_text(), control.fixture("label-ok")[0]
            )
            compose = json.loads((case / "environment/docker-compose.yaml").read_text())
            self.assertEqual(compose["services"]["main"]["network_mode"], "none")

    def test_discovery_uses_the_two_manifest_prompts_without_a_label_key(self):
        plan = self.root / "plan"
        subprocess.run(
            [sys.executable, "-B", control.__file__, "prepare", plan, "--discovery"],
            check=True,
        )
        manifest = json.loads(control.MANIFEST.read_text())
        self.assertEqual(
            {x.name for x in (plan / "tasks").iterdir()}, {"docker", "timer"}
        )
        for task in ("docker", "timer"):
            folder = plan / "tasks" / task
            case = next(c for c in manifest["cases"] if c["id"] == task)
            self.assertEqual(
                (folder / "instruction.md").read_text(),
                case["prompt"] + "\n" + manifest["instructions"],
            )
            script = (folder / "tests/test.sh").read_text()
            self.assertIn("fixture_intact", script)
            self.assertNotIn("/tmp/answer", script)
            for path in case["files"]:
                self.assertIn("/task/" + path, script)

    def test_integrity_alone_never_scores_advice(self):
        self.stats["n_errored_trials"] = 0
        self.interrupt = None
        self.ok = None
        for name in ("docker", "timer"):
            case = self.root / name
            (case / "agent").mkdir(parents=True)
            record = {
                "task_name": name,
                "trial_name": name,
                "finished_at": "done",
                "agent_info": {"name": "supervised-discovery"},
                "agent_result": {"metadata": {"terminal": "completed"}},
                "exception_info": None,
                "reward_valid": True,
                "verifier": {"finished_at": "done"},
                "verifier_result": {"rewards": {"fixture_intact": 1}},
            }
            save(case / "result.json", record)
            save(case / "agent/worker.json", {"task": name, "worker_ns": 200})
            (case / "agent/answer.txt").write_text("Deliberately unhelpful")
        self.assertEqual(
            self.check_batch(0, "--discovery"),
            {
                "planned": 2,
                "observed": 2,
                "intact": 2,
                "status": "review_required",
            },
        )
        self.check_batch(1)
        timing = case / "agent/worker.json"
        timing.unlink()
        self.check_batch(1, "--discovery")
        for task, elapsed in [
            ("docker", 4),
            ("timer", -1),
            ("timer", True),
            ("timer", 0),
        ]:
            save(timing, {"task": task, "worker_ns": elapsed})
            self.check_batch(1, "--discovery")
        save(timing, {"task": "timer", "worker_ns": 200})
        answer = case / "agent/answer.txt"
        answer.write_text("   ")
        self.check_batch(1, "--discovery")
        answer.write_text("Another answer")
        record["verifier_result"]["rewards"]["fixture_intact"] = 0
        save(case / "result.json", record)
        self.check_batch(1, "--discovery")

    def test_direct_discovery_times_the_worker_and_preserves_input(self):
        launcher = self.root / "launcher"
        launcher.write_text(
            "#!/usr/bin/env python3\n"
            "import json, sys\n"
            "print(json.dumps(dict(terminal='completed', answer=sys.stdin.read())))\n"
        )
        launcher.chmod(0o700)
        for task in ("docker", "timer"):
            folder = self.root / task
            subprocess.run(
                [sys.executable, "-B", worker.__file__, task, folder],
                env={"PATH": os.defpath, "TOOLING_WORKER": str(launcher)},
                check=True,
            )
            prompt, files = control.fixture(task)
            self.assertEqual(
                json.loads((folder / "answer.txt").read_text()),
                {"task": task, "instruction": prompt, "files": files},
            )
            timing = json.loads((folder / "worker.json").read_text())
            self.assertEqual(timing["task"], task)
            self.assertGreater(timing["worker_ns"], 0)

    def test_integration_pairs_share_inputs_and_hide_the_checks(self):
        for task, skill, files in (
            ("npm-preview", "tooling:mise", {"package.json", "package-lock.json"}),
            ("flake-choice", "tooling:mise", {"mise.toml", "bin/jq", "flake.nix"}),
            ("guide-link", "tooling:mise", {"mise.toml"}),
            ("git-ci", "tooling:arbitre", {"mise.toml", ".github/workflows/ci.yml"}),
            (
                "worktrees",
                "tooling:mise",
                {"mise.toml", "mise.dev.toml", "site/index.html", "updated/index.html"},
            ),
        ):
            plain = worker.request_for(task)
            guided = worker.request_for(task + "-guided")
            self.assertEqual(set(plain["files"]), files)
            self.assertEqual(plain["files"], guided["files"])
            self.assertTrue(plain["instruction"].endswith(control.INSTRUCTIONS))
            self.assertEqual(guided["instruction"], f"${skill} " + plain["instruction"])
        with self.assertRaises(worker.ControlError):
            worker.request_for("unknown")

    def test_native_discovery_prompts_stop_before_the_rubric(self):
        for task, end in (
            ("npm-preview", "verification steps would you recommend?"),
            ("flake-choice", "without running any startup hook?"),
            ("guide-link", "avoid changing team instructions?"),
        ):
            request = worker.request_for(task)
            prompt = request["instruction"].removesuffix("\n" + control.INSTRUCTIONS)
            self.assertTrue(prompt.endswith(end))
            self.assertNotIn("$tooling:", prompt)
            self.assertNotIn("Review decisions", prompt)
        with self.assertRaises(worker.ControlError):
            worker.native_prompt(999)

    def test_invalid_worker_reply_is_never_an_answer(self):
        for data in [
            None,
            {"terminal": "interrupted"},
            {"terminal": "completed", "answer": "  "},
            {"terminal": "failed", "answer": "text"},
        ]:
            with self.assertRaises(worker.ControlError):
                worker.completed_answer(data)

    def test_one_verified_and_one_interrupted_is_incomplete(self):
        self.assertEqual(
            self.check_batch(2),
            {
                "status": "incomplete",
                "planned": 2,
                "observed": 2,
                "verified": 1,
                "interrupted": 1,
                "failed": 0,
            },
        )

    def test_single_trial_requires_explicit_plan_and_verified_success(self):
        plan = self.root / "plan"
        subprocess.run(
            [sys.executable, "-B", control.__file__, "prepare", plan, "--single"],
            check=True,
        )
        self.assertEqual([p.name for p in (plan / "tasks").iterdir()], ["label-ok"])
        self.interrupt = None
        self.summary["n_total_trials"] = self.stats["n_completed_trials"] = 1
        self.stats["n_errored_trials"] = 0
        self.check_batch(1)
        self.assertEqual(self.check_batch(0, "--single")["status"], "complete")
        self.ok["verifier_result"] = None
        self.check_batch(1, "--single")

    def test_agent_timeout_skips_verification_in_both_plans(self):
        for failures in (control.INTERRUPTION, control.FAULTS, {}):
            root = self.root / str(len(failures))
            control.prepare(root, failures)
            config = json.loads((root / "control.json").read_text())
            self.assertEqual(
                config["override_error_policy"]["AgentTimeoutError"],
                {
                    "should_grade": False,
                    "should_retry": False,
                    "has_valid_reward": False,
                },
            )
            self.assertEqual(
                {p.name for p in (root / "tasks").iterdir()}, {"label-ok", *failures}
            )

    def test_faults_require_distinct_exit_evidence_and_no_grades(self):
        self.summary["n_total_trials"] = self.stats["n_completed_trials"] = 5
        self.stats["n_errored_trials"] = 4
        self.interrupt = None
        records = {}
        for name, code in (
            ("prepare", 78),
            ("timeout", 124),
            ("kill", -9),
            ("deadline", None),
        ):
            result = dict(
                self.ok,
                task_name="label-" + name,
                trial_name=name,
                agent_result={
                    "metadata": None if code is None else {"worker_exit": code}
                },
                exception_info={
                    "exception_type": "AgentTimeoutError"
                    if code is None
                    else "ControlError"
                },
                reward_valid=False,
                verifier=None,
                verifier_result=None,
            )
            records[name] = result
            save(self.root / name / "result.json", result)
        self.assertEqual(
            self.check_batch(2, "--faults"),
            {
                "planned": 5,
                "observed": 5,
                "verified": 1,
                "interrupted": 0,
                "failed": 4,
                "status": "incomplete",
            },
        )
        self.check_batch(1)
        for name, changes in (
            (
                "deadline",
                {"reward_valid": True, "verifier_result": {"rewards": {"reward": 0.0}}},
            ),
            ("timeout", {"agent_result": records["prepare"]["agent_result"]}),
            ("kill", {"agent_result": {"metadata": {"worker_exit": 137}}}),
            ("prepare", {"agent_result": {"metadata": None}}),
        ):
            with self.subTest(name=name):
                path = self.root / name / "result.json"
                save(path, records[name] | changes)
                self.check_batch(1, "--faults")
                save(path, records[name])

    def test_missing_trial(self):
        self.interrupt = None
        self.assertEqual(self.check_batch(1)["status"], "invalid")

    def test_duplicate_trial(self):
        save(self.root / "copy/result.json", dict(self.ok, trial_name="copy"))
        self.check_batch(1)

    def test_inconsistent_evidence(self):
        for row, key, value in [
            (self.stats, "n_retries", 1),
            (self.stats, "n_errored_trials", 0),
            (self.summary, "finished_at", None),
            (self.interrupt, "exception_info", {"exception_type": "ControlError"}),
            (self.interrupt, "verifier_result", self.ok["verifier_result"]),
            (self.interrupt, "agent_result", None),
            (self.ok, "verifier_result", {"rewards": {"reward": 0}}),
            (self.ok, "exception_info", {"exception_type": "AgentTimeoutError"}),
            (self.ok, "verifier", None),
        ]:
            with self.subTest(key=key):
                original = row[key]
                row[key] = value
                self.check_batch(1)
                row[key] = original


if __name__ == "__main__":
    unittest.main()
