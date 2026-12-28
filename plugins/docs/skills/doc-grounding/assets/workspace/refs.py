"""Resolve trusted, local project pins without importing upstream configuration."""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def git(path, *args):
    # The caller may itself be inside another Git repository or a hook.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(
        GIT_CONFIG_NOSYSTEM="1",
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_NO_LAZY_FETCH="1",
        GIT_NO_REPLACE_OBJECTS="1",
        GIT_ALLOW_PROTOCOL="file",
        GIT_TERMINAL_PROMPT="0",
    )
    result = subprocess.run(
        [
            "git",
            "--no-optional-locks",
            "-c",
            "core.hooksPath=/dev/null",
            "-c",
            "core.fsmonitor=false",
            "-C",
            str(path),
            *args,
        ],
        check=False,
        env=env,
        capture_output=True,
        text=True,
        errors="replace",
    )
    if result.returncode:
        raise ValueError(f"Git {args[0]} failed in {path}")
    return result.stdout.strip()


def entries():
    for manifest in sorted((ROOT / "projects").glob("*.toml")):
        data = tomllib.loads(manifest.read_text())
        if (
            not data
            or set(data) - {"bootstrap", "git", "file"}
            or set(data.get("bootstrap", {})) - {"repos"}
        ):
            raise ValueError(f"Unknown section in {manifest.name}")
        repos = data.get("bootstrap", {}).get("repos", {})
        # Accept a static pinned mise profile without evaluating Tera.
        for path, repo in repos.items():
            if set(repo) != {"url", "ref"}:
                raise ValueError("Expected static mise repos with url and ref")
            yield manifest.stem, Path(path).name, dict(repo, path=path, docs="docs")
        if not (repos or data.get("git") or data.get("file")):
            raise ValueError(f"No references in {manifest.name}")
        for kind in ("git", "file"):
            for name, spec in data.get(kind, {}).items():
                required = (
                    {"path", "sha256"} if kind == "file" else {"path", "url", "ref"}
                )
                allowed = {"source"} if kind == "file" else {"docs", "bare", "sparse"}
                if not required <= spec.keys() or spec.keys() - required - allowed:
                    raise ValueError(f"Invalid {kind} entry in {manifest.name}")
                yield manifest.stem, name, spec


def location(spec):
    path = Path(spec["path"]).expanduser()
    if not path.is_absolute():
        path = ROOT / path
    if spec.get("bare"):
        key = hashlib.sha256(spec["url"].encode()).hexdigest()
        return path, ROOT / "trees" / key / spec["ref"]
    return path, path


def verify(spec, action):
    source, tree = location(spec)
    if "sha256" in spec:
        if action in ("trial", "prepare"):
            raise ValueError("Expected a Git reference")
        if source.is_symlink() or not source.is_file():
            raise ValueError("Missing or linked file")
        with source.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != spec["sha256"]:
                raise ValueError("File digest differs")
        return source

    rev = spec["ref"]
    if not re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", rev):
        raise ValueError("Expected a full commit ID")
    if source.is_symlink() or git(source, "remote", "get-url", "origin") != spec["url"]:
        raise ValueError("Unexpected origin or linked source")
    if spec.get("bare"):
        if git(source, "rev-parse", "--is-bare-repository") != "true":
            raise ValueError("Expected bare repository")
        if git(source, "rev-parse", "--verify", rev + "^{commit}") != rev:
            raise ValueError("Commit unavailable locally")
        if action == "prepare" and not tree.exists() and not tree.is_symlink():
            tree.parent.mkdir(parents=True, exist_ok=True)
            git(source, "worktree", "add", "--detach", str(tree), rev)
        if not tree.is_dir():
            raise ValueError("Missing reading tree. Run refs:prepare")
        common = git(tree, "rev-parse", "--path-format=absolute", "--git-common-dir")
        if Path(common).resolve() != source.resolve():
            raise ValueError("Tree belongs to another repository")
    if (
        tree.is_symlink()
        or Path(git(tree, "rev-parse", "--show-toplevel")) != tree.resolve()
    ):
        raise ValueError("Expected checkout root")
    if git(tree, "rev-parse", "HEAD") != rev:
        raise ValueError("Checkout moved away from the pin")
    if git(
        tree,
        "status",
        "--porcelain",
        "--untracked-files=normal",
        "--ignored=matching",
        "--ignore-submodules=none",
    ):
        raise ValueError("Local edits detected")
    flags = git(tree, "ls-files", "-v", "-z").split("\0")
    if any(
        f and (f[0].islower() or (f[0] == "S" and not spec.get("sparse")))
        for f in flags
    ):
        raise ValueError("Hidden changes or unexpected sparse checkout")
    if "docs" in spec:
        docs = (tree / spec["docs"]).resolve(strict=True)
        if not docs.is_relative_to(tree.resolve()):
            raise ValueError("Document path escapes checkout")
    if action == "trial":
        if spec.get("sparse"):
            raise ValueError("Use a full source checkout for trials")
        # No alternates, upstream remote, linked worktree state or inherited hooks.
        dest = Path(tempfile.mkdtemp(prefix="refs-"))
        try:
            fmt = git(tree, "rev-parse", "--show-object-format")
            git(dest, "init", "--quiet", f"--object-format={fmt}")
            git(
                dest,
                "fetch",
                "--no-tags",
                "--no-recurse-submodules",
                "--depth=1",
                str(tree.resolve()),
                rev,
            )
            git(dest, "checkout", "--detach", rev)
            if git(dest, "rev-parse", "HEAD") != rev:
                raise ValueError("Trial revision mismatch")
            return dest
        except Exception:
            shutil.rmtree(dest)
            raise
    return tree


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["list", "check", "path", "prepare", "trial"])
    parser.add_argument("selectors", nargs="*")
    args = parser.parse_args()
    selectors = args.selectors
    single = args.action not in ("list", "check")
    if len(selectors) != (2 if single else 0):
        parser.error("Use a project and a name for path, prepare or trial")
    pins = {}
    for project, name, spec in entries():
        if (project, name) in pins:
            raise ValueError(f"Duplicate reference {project}/{name}")
        pins[project, name] = spec
    if not pins:
        raise ValueError("No project references")
    if single:
        key = tuple(selectors)
        if key not in pins:
            raise ValueError("Unknown reference")
        print(verify(pins[key], args.action))
    elif args.action == "list":
        print(
            json.dumps(
                [
                    {
                        "project": p,
                        "name": n,
                        "revision": s.get("ref", s.get("sha256")),
                        "path": str(location(s)[1]),
                        "kind": "file" if "sha256" in s else "git",
                        "docs": s.get("docs"),
                    }
                    for (p, n), s in pins.items()
                ],
                indent=2,
            )
        )
    else:
        failed = False
        for (project, name), spec in pins.items():
            try:
                print(project, name, verify(spec, args.action))
            except (OSError, ValueError) as error:
                print(project, name, error, file=sys.stderr)
                failed = True
        return int(failed)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, TypeError, KeyError) as error:
        sys.exit(str(error))
