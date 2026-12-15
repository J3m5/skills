"""Sync Microsoft Playwright CLI references and licensing, keeping local guidance."""

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath

from sync_helpers import fetch, git_reader, install, matches, read_files, write_files

UPSTREAM = "https://github.com/microsoft/playwright-cli"
SOURCE = PurePosixPath("skills/playwright-cli")
TARGET = Path(__file__).resolve().parents[1] / SOURCE
LICENSES = ("LICENSE", "NOTICE", "NOTICE.md")
MANAGED = {"references", "UPSTREAM.md", *LICENSES}


def pinned_ref(target):
    record = (target / "UPSTREAM.md").read_text(encoding="utf-8")
    commits = re.findall(r"^Commit `([a-f0-9]{40})`", record, re.MULTILINE)
    if len(commits) != 1:
        raise ValueError("expected exactly one commit in Playwright CLI UPSTREAM.md")
    return commits[0]


def render(commit, git, target, destination):
    files = read_files(git, commit, SOURCE / "references", *LICENSES)
    if PurePosixPath("LICENSE") not in files:
        raise ValueError("missing upstream LICENSE")
    mapped = {
        path.relative_to(SOURCE) if path.is_relative_to(SOURCE) else path: blob
        for path, blob in files.items()
    }
    entry = (target / "SKILL.md").read_text(encoding="utf-8")
    linked = set(re.findall(r"\]\((references/[^)#]+)", entry))
    missing = linked - {str(path) for path in mapped}
    if not linked or missing:
        raise ValueError(f"check local links to upstream references: {sorted(missing)}")

    # Only the references and attribution files belong to upstream.
    for child in target.iterdir():
        if child.name in MANAGED:
            continue
        if child.is_symlink() or (
            child.is_dir() and any(p.is_symlink() for p in child.rglob("*"))
        ):
            raise ValueError(f"unexpected local symlink: {child}")
        if child.is_dir():
            shutil.copytree(child, destination / child.name)
        else:
            shutil.copy2(child, destination / child.name)
    write_files(destination, mapped)
    (destination / "UPSTREAM.md").write_text(
        "# Upstream source\n\n"
        f"References from [Microsoft Playwright CLI]({UPSTREAM}/tree/{commit}/{SOURCE}/references).\n"
        "The skill entrypoint is maintained locally.\n\n"
        f"Commit `{commit}`. The [upstream license](LICENSE) comes from the same revision.\n",
        encoding="utf-8",
    )


def sync(target, *, ref=None, checkout=None, check=False):
    ref = ref or pinned_ref(target)
    with tempfile.TemporaryDirectory(prefix="playwright-skill-") as temp:
        root = Path(temp)
        if checkout is None:
            repo = root / "repo"
            repo.mkdir()
            commit, git = fetch(f"{UPSTREAM}.git", ref, repo)
        else:
            git = git_reader(checkout)
            commit = (
                git("rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}")
                .decode()
                .strip()
            )
        expected = root / "rendered"
        expected.mkdir()
        render(commit, git, target, expected)
        if not matches(expected, target):
            if check:
                raise ValueError(f"Playwright CLI references differ from {commit}")
            install(expected, target)
    return commit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--ref", help="release tag or revision, defaults to recorded commit"
    )
    parser.add_argument(
        "--checkout", type=Path, help="read from a local upstream checkout"
    )
    parser.add_argument(
        "--check", action="store_true", help="report drift without writing"
    )
    args = parser.parse_args()
    commit = sync(TARGET, ref=args.ref, checkout=args.checkout, check=args.check)
    print(f"Playwright CLI references match {commit}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"Playwright CLI sync failed: {error}")
