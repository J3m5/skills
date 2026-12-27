"""Build and reconcile Harbor controls for read-only tooling trials."""

import argparse
import hashlib
import json
import shlex
from pathlib import Path

from tooling_fixture import CASES, MANIFEST

DISCOVERY = ("docker", "timer")
INSTRUCTIONS = json.loads(MANIFEST.read_text())["instructions"]


def fixture(task):
    name = task if task in DISCOVERY else "label"
    case = CASES[name]
    return case["prompt"] + "\n" + INSTRUCTIONS, case["files"]


# Only accept the observed signal or error for each requested injection.
INTERRUPTION = {"label-interrupt": ("TurnInterrupted", {"terminal": "interrupted"})}
FAULTS = {
    "label-prepare": ("ControlError", {"worker_exit": 78}),
    "label-timeout": ("ControlError", {"worker_exit": 124}),
    "label-kill": ("ControlError", {"worker_exit": -9}),
    "label-deadline": ("AgentTimeoutError", None),
}
TASKS = ("label-ok", *INTERRUPTION, *FAULTS)


def prepare(root, failures=INTERRUPTION, *, discovery=False):
    if discovery:
        failures = {}
    root.mkdir(mode=0o700)
    policy = {"should_retry": False, "should_grade": False, "has_valid_reward": False}
    agent = "DiscoveryAgent" if discovery else "LabelAgent"
    config = {
        "agents": [{"import_path": f"tooling_harbor_agent:{agent}"}],
        "datasets": [{"path": str((root / "tasks").resolve())}],
        "n_concurrent_trials": 1,
        "n_samples": 1,
        "retry": {"max_retries": 0},
        "environment": {"force_build": False},
        "override_error_policy": {
            name: policy
            for name in ("TurnInterrupted", "ControlError", "AgentTimeoutError")
        },
    }
    (root / "control.json").write_text(json.dumps(config))
    tasks = DISCOVERY if discovery else ("label-ok", *failures)
    for task in tasks:
        timeout = 150 if failures else 270
        prepare_task(
            root / "tasks" / task, task, 45 if task == "label-deadline" else timeout
        )


def prepare_task(case, task, timeout):
    prompt, files = fixture(task)
    # Local BusyBox only. Harbor invokes bash for the POSIX verifier.
    setup = [
        "printf '%s\\n' '#!/bin/sh' 'exec /bin/sh \"$@\"' > /bin/bash",
        "chmod +x /bin/bash",
        "mkdir /task",
    ]

    for path, content in files.items():
        target = shlex.quote("/task/" + path)
        if "/" in path:
            setup.append("mkdir -p " + shlex.quote("/task/" + str(Path(path).parent)))
        setup.append(f"printf %s {shlex.quote(content)} > {target}")

    service = {
        "command": [
            "sh",
            "-ec",
            "; ".join([*setup, "exec sleep 360"]).replace("$", "$$"),
        ],
        "network_mode": "none",
        "pull_policy": "never",
        "security_opt": ["no-new-privileges:true"],
        "cap_drop": ["ALL"],
        "cap_add": ["DAC_OVERRIDE", "FOWNER"],
    }
    expected = {"/task/" + k: v for k, v in files.items()}
    if task in DISCOVERY:
        report = (
            """printf '{"fixture_intact":%s}\\n' "$score" >/logs/verifier/reward.json"""
        )
    else:
        expected["/tmp/answer"] = "Run audit"
        report = 'echo "$score" >/logs/verifier/reward.txt'
    checks = "".join(
        f"{hashlib.sha256(content.encode()).hexdigest()}  {path}\n"
        for path, content in expected.items()
    )
    (case / "environment").mkdir(parents=True)
    (case / "tests").mkdir()
    (case / "task.toml").write_text(
        'schema_version = "1.4"\n[environment]\ndocker_image = "busybox:musl"\n'
        f"[agent]\ntimeout_sec = {timeout}\n"
    )
    (case / "instruction.md").write_text(prompt)
    (case / "environment/docker-compose.yaml").write_text(
        json.dumps({"services": {"main": service}})
    )
    test = case / "tests/test.sh"
    test.write_text(
        "#!/bin/sh\nif sha256sum -c - <<'CHECKS'\n"
        + checks
        + "CHECKS\nthen score=1; else score=0; fi\n"
        + report
        + "\n"
    )
    test.chmod(0o700)


def reconcile(job, failures=INTERRUPTION, *, discovery=False):
    """Treat the plan as authoritative even if the job reports a perfect mean."""
    if discovery:
        failures = {}
    positives = DISCOVERY if discovery else ("label-ok",)
    planned = {*positives, *failures}
    agent = "supervised-discovery" if discovery else "supervised-label"
    summary = json.loads((job / "result.json").read_text())
    stats = summary["stats"]
    if (
        not summary["finished_at"]
        or summary["n_total_trials"] != len(planned)
        or stats["n_completed_trials"] != len(planned)
        or stats["n_errored_trials"] != len(failures)
        or any(
            stats[k]
            for k in (
                "n_retries",
                "n_running_trials",
                "n_pending_trials",
                "n_cancelled_trials",
            )
        )
    ):
        raise ValueError("Unfinished job or unexpected attempts")

    trials = {}
    for path in job.glob("*/result.json"):
        trial = json.loads(path.read_text())
        name = trial["task_name"]
        if (
            name not in planned
            or name in trials
            or trial["trial_name"] != path.parent.name
            or not trial["finished_at"]
            or trial["agent_info"]["name"] != agent
        ):
            raise ValueError("Unexpected or duplicate attempt")
        trials[name] = trial
    if set(trials) != planned:
        raise ValueError("Missing attempt")

    for task in positives:
        success = trials[task]
        reward = "fixture_intact" if discovery else "reward"
        if (
            success["agent_result"]["metadata"] != {"terminal": "completed"}
            or success["exception_info"] is not None
            or success["reward_valid"] is not True
            or not success["verifier"]["finished_at"]
            or success["verifier_result"]["rewards"] != {reward: 1.0}
        ):
            raise ValueError("Missing independently verified success")
        if discovery:
            logs = job / success["trial_name"] / "agent"
            timing = json.loads((logs / "worker.json").read_text())
            if (
                timing["task"] != task
                or type(timing["worker_ns"]) is not int
                or timing["worker_ns"] <= 0
            ):
                raise ValueError("Invalid worker timing")
            if not (logs / "answer.txt").read_text().strip():
                raise ValueError("Missing answer for independent review")
    if discovery:
        return {
            "status": "review_required",
            "planned": len(planned),
            "observed": len(trials),
            "intact": len(positives),
        }
    for task, (error, metadata) in failures.items():
        trial = trials[task]
        if (
            trial["agent_result"]["metadata"] != metadata
            or trial["exception_info"]["exception_type"] != error
            or trial["reward_valid"] is not False
            or trial["verifier_result"] is not None
            or trial["verifier"] is not None
        ):
            raise ValueError(f"Unexpected failure evidence for {task}")
    return {
        "status": "incomplete" if failures else "complete",
        "planned": len(planned),
        "observed": len(trials),
        "verified": 1,
        "interrupted": int("label-interrupt" in failures),
        "failed": len(failures.keys() - INTERRUPTION.keys()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "check"))
    parser.add_argument("path", type=Path)
    plan = parser.add_mutually_exclusive_group()
    parser.set_defaults(failures=INTERRUPTION)
    plan.add_argument(
        "--single",
        dest="failures",
        action="store_const",
        const={},
        help="use only the positive control with the supplied launcher",
    )
    plan.add_argument(
        "--faults",
        dest="failures",
        action="store_const",
        const=FAULTS,
        help="use the four infrastructure failures instead of turn cancellation",
    )
    plan.add_argument(
        "--discovery",
        action="store_true",
        help="collect Docker and timer answers for blind review",
    )
    args = parser.parse_args()
    failures = {} if args.discovery else args.failures
    if args.action == "prepare":
        prepare(args.path, failures, discovery=args.discovery)
        return 0
    try:
        report = reconcile(args.path, failures, discovery=args.discovery)
    except (OSError, KeyError, TypeError, ValueError):
        print(
            json.dumps(
                {
                    "status": "invalid",
                    "planned": len(DISCOVERY) if args.discovery else 1 + len(failures),
                }
            )
        )
        return 1
    print(json.dumps(report))
    return 2 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
