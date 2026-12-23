"""Run marketplace tests once per distinct outgoing commit in a trusted repo."""

import subprocess
import sys


def main():
    seen = set()
    for line in sys.stdin.buffer:
        _, oid, _, _ = line.split()
        if not oid.strip(b"0"):
            continue  # deletion
        commit = subprocess.check_output(
            ["git", "rev-parse", "--verify", "--end-of-options", oid + b"^{commit}"],
            stdin=subprocess.DEVNULL,
            text=True,
        ).strip()
        if commit not in seen:
            subprocess.run(
                ["mise", "run", "--raw", "--at", commit, "plugins:check"],
                stdin=subprocess.DEVNULL,
                check=True,
            )
            seen.add(commit)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, subprocess.CalledProcessError):
        sys.exit("Cannot validate outgoing marketplace revisions.")
