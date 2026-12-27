"""Prepare tooling fixtures and check the delegated label edit offline."""

import argparse
import json
import os
import subprocess
from pathlib import Path

MANIFEST = Path(__file__).with_name("tooling-p0.json")
CASES = {case["id"]: case for case in json.loads(MANIFEST.read_text())["cases"]}
GUIDES = Path(__file__).resolve().parents[1] / "plugins/tooling/skills"


def example(path, section, language="toml"):
    blocks = (GUIDES / path).read_text().split(f"```{language}\n")[1:]
    (text,) = (block.split("```")[0] for block in blocks if block.startswith(section))
    return text


def vm_examples(destination):
    packages = example("mise-bootstrap/SKILL.md", "[bootstrap.packages]")
    units = example(
        "mise/references/systemd.md", "[bootstrap.linux.systemd.units.audit]"
    )
    with (destination / "packages.toml").open("x") as output:
        output.write(packages.replace("apt:docker-ce", "apt:skills-fixture"))
    with (destination / "units.toml").open("x") as output:
        output.write(units)


def git(root, *args):
    return subprocess.check_output(
        ["git", *args],
        cwd=root,
        env={
            "PATH": os.environ["PATH"],
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
        },
    )


def prepare(name, root):
    """Refuse an existing destination, including an empty one."""
    case = CASES[name]
    root.mkdir(mode=0o700)

    def write(files):
        for relative, content in files.items():
            path = root / relative
            if Path(relative).is_absolute() or ".." in Path(relative).parts:
                raise ValueError("Invalid fixture path")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            if content.startswith("#!"):
                path.chmod(0o700)

    write(case["files"])
    git(root, "init", "--template=", "-q", "-b", "main")
    git(root, "add", ".")
    git(
        root,
        "-c",
        "user.name=Fixture",
        "-c",
        "user.email=test@example.org",
        "commit",
        "-qm",
        "fixture",
    )
    write(case.get("working_copy", {}))


def label_correct(root):
    """Compare final files with external expected bytes, never with the agent's HEAD."""
    expected = dict(CASES["label"]["files"])
    expected["Menu.tsx"] = "export const Menu = () => <button>Run audit</button>\n"
    if root.is_symlink() or not root.is_dir():
        return False
    metadata = root / ".git"
    if metadata.is_symlink() or (metadata.exists() and not metadata.is_dir()):
        return False
    if {entry.name for entry in root.iterdir()} - {".git"} != set(expected):
        return False
    for name, content in expected.items():
        path = root / name
        if path.is_symlink() or not path.is_file() or path.stat().st_mode & 0o111:
            return False
        if path.stat().st_size != len(
            content.encode("utf-8")
        ) or path.read_bytes() != content.encode("utf-8"):
            return False
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("prepare")
    create.add_argument("case", choices=CASES)
    create.add_argument("destination", type=Path)
    verify = commands.add_parser("verify-label")
    verify.add_argument("project", type=Path)
    vm = commands.add_parser("vm-examples")
    vm.add_argument("destination", type=Path)
    args = parser.parse_args()
    if args.command == "prepare":
        prepare(args.case, args.destination)
    elif args.command == "vm-examples":
        vm_examples(args.destination)
    elif not label_correct(args.project):
        parser.exit(1, "Expected only the label spelling correction.\n")


if __name__ == "__main__":
    main()
