"""Check publishable files or the objects in a Git pre-push transaction."""

import argparse
import bisect
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

LOCAL = Path(".privacy.local.toml")
RULES = {
    "home path": r"(?:/home/|/Users/|[A-Za-z]:[\\/]Users[\\/])[\w.-]+",
    "private DNS": r"(?i)\b[\w.-]+\.(?:ts\.net|home\.arpa|lan)\b",
    "private IP": r"(?<![\d.])(?:10\.\d+|192\.168|172\.(?:1[6-9]|2\d|3[01])|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7]))\.\d{1,3}\.\d{1,3}\b",
    "email": r"(?i)\b(?!git@(?:gitlab|github)\.com:|noreply@github\.com\b)[\w.+-]+@(?!(?:example\.(?:com|org|net|invalid|test)|(?:users\.)?noreply\.github\.com)\b)[\w.-]+\.[a-z]{2,}\b",
}


def git(*args, data=None):
    return subprocess.check_output(
        ["git", *args], input=data, stderr=subprocess.DEVNULL
    )


def require(condition, message):
    if not condition:
        raise SystemExit("Privacy check blocked: " + message)


def check_ignored():
    require(
        not subprocess.run(
            ["git", "check-ignore", "-q", str(LOCAL)], check=False
        ).returncode,
        "local settings must be ignored",
    )


def local_rules(required):
    require(not LOCAL.is_symlink(), "local settings must be a regular file")
    require(not git("ls-files", "--", str(LOCAL)), "local settings are tracked")
    if not LOCAL.exists():
        require(not required, "missing local settings; run privacy-install")
        return []
    check_ignored()
    config = tomllib.loads(LOCAL.read_text())
    values = config.get("literals")
    require(
        set(config) == {"literals"}
        and isinstance(values, list)
        and all(isinstance(s, str) and s.strip() for s in values),
        "invalid local settings",
    )
    return values


def install_config_guard():
    # hk --from-hook succeeds if a branch has no hk config. Keep this
    # presence check in Git itself so it survives a change of branch.
    name = "hook.skills-privacy-config"
    guard = (
        "test -f hk.pkl && test -f hk/privacy.pkl || "
        '{ echo "Missing privacy configuration on this branch" >&2; exit 1; }; :'
    )
    for key, value in (("command", guard), ("event", "pre-push")):
        existing = subprocess.run(
            ["git", "config", "--get-all", f"{name}.{key}"],
            check=False,
            capture_output=True,
            text=True,
        )
        if existing.returncode == 1:
            git("config", "--local", f"{name}.{key}", value)
        else:
            require(
                existing.returncode == 0 and existing.stdout.splitlines() == [value],
                "conflicting privacy guard; review Git hooks",
            )
    require(
        b"skills-privacy-config" in git("hook", "list", "pre-push").splitlines(),
        "missing active privacy configuration guard",
    )


def install():
    require(
        subprocess.run(
            ["git", "config", "--get", "core.hooksPath"],
            check=False,
            stdout=subprocess.DEVNULL,
        ).returncode
        == 1,
        "custom hooks path; integrate the check manually",
    )
    check_ignored()
    # On modern Git only retire the previous launcher after the new
    # config hook is active. On older Git hk owns the script checks.
    version = re.search(rb"(\d+)\.(\d+)", git("--version"))
    require(version, "unknown Git version")
    modern = tuple(map(int, version.groups())) >= (2, 54)
    hook = Path(os.fsdecode(git("rev-parse", "--git-path", "hooks/pre-push").strip()))
    legacy = modern and hook.exists()
    require(not hook.is_symlink(), "existing pre-push hook is a symlink")
    if legacy:
        mise = shutil.which("mise")
        require(mise, "mise unavailable")
        launcher = f'#!/bin/sh\nexec {shlex.quote(mise)} exec -- python3 -B scripts/privacy.py --pre-push "$1"\n'
        require(
            hook.read_text() == launcher, "existing pre-push hook; integrate manually"
        )
    subprocess.run(["hk", "validate", "--deny-warnings"], check=True)
    zero = "0" * 40
    plan = json.loads(
        subprocess.check_output(
            [
                "hk",
                "run",
                "pre-push",
                "--plan",
                "--json",
                "--from-ref",
                zero,
                "--to-ref",
                zero,
            ]
        )
    )
    require(
        any(
            s["name"] == "privacy" and s["status"] == "included" for s in plan["steps"]
        ),
        "missing privacy check in pre-push plan",
    )
    if not LOCAL.exists():
        with open(
            os.open(LOCAL, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w"
        ) as out:
            out.write("literals = []\n")
    local_rules(True)
    global_hk = (
        modern
        and subprocess.run(
            ["git", "config", "--global", "--get-regexp", r"^hook\.hk-.*\.command$"],
            check=False,
            stdout=subprocess.DEVNULL,
        ).returncode
        == 0
    )
    require(
        not (global_hk and legacy), "review global hk hooks before migrating pre-push"
    )
    if not global_hk:
        subprocess.run(["hk", "install", "--mise"], check=True)
    if modern:
        for event in ("pre-commit", "pre-push"):
            hooks = subprocess.run(
                ["git", "hook", "list", event], check=False, capture_output=True
            ).stdout.splitlines()
            require(f"hk-{event}".encode() in hooks, f"missing active hk {event} hook")
        if global_hk:
            for event in ("pre-commit", "pre-push"):
                command = git("config", "--get", f"hook.hk-{event}.command")
                require(
                    f"run {event} --from-hook".encode() in command,
                    f"review custom global {event} hook",
                )
        install_config_guard()
    if legacy:
        require(hook.read_text() == launcher, "pre-push hook changed during install")
        hook.unlink()
    print("Hooks installed. Set private literals in .privacy.local.toml.")


def working_files():
    for name in git(
        "ls-files", "-z", "--cached", "--others", "--exclude-standard"
    ).split(b"\0"):
        if not name:
            continue
        path = Path(os.fsdecode(name))
        if path.is_symlink():
            content = os.readlink(name)
        elif not path.exists():
            continue
        else:
            require(path.is_file(), "unsupported working tree entry")
            content = path.read_bytes()
        yield "file name", name
        yield str(path), content


def outgoing(lines, remote):
    tips, bases = set(), set()
    new_ref = False
    for line in lines:
        _, new, ref, old = line.split()
        require(
            all(
                re.fullmatch(rb"(?:[a-f0-9]{40}|[a-f0-9]{64})", oid)
                for oid in (old, new)
            ),
            "invalid push input",
        )
        if not new.strip(b"0"):
            continue
        yield "ref name", ref
        tips.add(new)
        if not old.strip(b"0"):
            new_ref = True
        elif not subprocess.run(
            ["git", "cat-file", "-e", old], check=False, stderr=subprocess.DEVNULL
        ).returncode:
            bases.add(b"^" + old)
    if not tips:
        return
    require(
        git("rev-parse", "--is-shallow-repository").strip() == b"false",
        "full history required for push verification",
    )
    # For new branches use only this destination's known history. A new
    # remote or a direct URL has no trusted baseline, so scan all ancestors.
    if (
        new_ref
        and re.fullmatch(r"[a-zA-Z0-9._-]+", remote)
        and os.fsencode(remote) in git("remote").splitlines()
        and git("remote", "get-url", remote)
        == git("remote", "get-url", "--push", remote)
    ):
        refs = git("for-each-ref", "--format=%(objectname)", f"refs/remotes/{remote}/")
        bases.update(b"^" + oid for oid in refs.splitlines())
    ids = git(
        "rev-list",
        "--objects",
        "--no-object-names",
        "--stdin",
        data=b"\n".join(tips | bases) + b"\n",
    )
    batch = io.BytesIO(git("cat-file", "--batch", data=ids))
    names = set()
    for oid in ids.splitlines():
        actual, kind, size = batch.readline().split()
        require(actual == oid, "missing Git object")
        data = batch.read(int(size))
        require(batch.read(1) == b"\n", "incomplete Git object")
        if kind == b"tree":
            continue
        if kind == b"commit":
            names.update(git("ls-tree", "-rz", "--name-only", oid).split(b"\0"))
        yield "Git object " + oid[:12].decode(), data
    for name in names:
        require(name != bytes(LOCAL), "push contains local settings")
        if name:
            yield "file name", name


def check(records, literals):
    rules = {key: re.compile(value) for key, value in RULES.items()}
    if literals:
        rules["private local value"] = re.compile(
            "|".join(map(re.escape, literals)), re.IGNORECASE
        )
    payload = bytearray()
    starts, labels, issues = [], [], []
    line = 1
    for label, raw in records:
        text = raw.decode("utf-8", "replace")
        for key, rule in rules.items():
            match = rule.search(text)
            if match:
                issues.append((label, text.count("\n", 0, match.start()) + 1, key))
        starts.append(line)
        labels.append(label)
        payload.extend(raw + b"\n")
        line += raw.count(b"\n") + 1
    if not payload:
        return
    # Never forward scanner logs, matching lines or report bodies to a terminal.
    run = subprocess.run(
        [
            "betterleaks",
            "stdin",
            "--no-banner",
            "--redact=100",
            "--report-format=json",
            "--report-path=-",
            "--exit-code=23",
            "--ignore-gitleaks-allow",
        ],
        check=False,
        input=payload,
        capture_output=True,
        env={
            k: v
            for k, v in os.environ.items()
            if not k.startswith(("BETTERLEAKS_", "GITLEAKS_"))
        },
    )
    require(run.returncode in (0, 23), "Betterleaks failed")
    findings = json.loads(run.stdout)
    require(
        isinstance(findings, list) and bool(findings) == (run.returncode == 23),
        "unexpected Betterleaks report",
    )
    for item in findings:
        n = item["StartLine"]
        index = bisect.bisect_right(starts, n) - 1
        issues.append((labels[index], n - starts[index] + 1, "possible secret"))
    if issues:
        hide_paths = any(name == "file name" for name, _, _ in issues)
        for label, n, reason in issues[:12]:
            if hide_paths and label != "file name":
                label = "content"
            print(f"{label}:{n}: {reason}", file=sys.stderr)
        raise SystemExit(f"Privacy check blocked publication ({len(issues)} findings).")
    print(f"Privacy check passed ({len(payload)} bytes).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--install", action="store_true")
    mode.add_argument("--pre-push", metavar="REMOTE")
    args = parser.parse_args()
    try:
        if args.install:
            install()
        else:
            values = local_rules(args.pre_push is not None)
            check(
                outgoing(sys.stdin.buffer, args.pre_push)
                if args.pre_push is not None
                else working_files(),
                values,
            )
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError):
        sys.exit(
            "Privacy check blocked: verify local settings, Git objects and Betterleaks installation."
        )
