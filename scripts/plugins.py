"""Validate both marketplaces, generate the Claude catalog or plan Codex installs."""

import argparse
import json
import re
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
NAME = r"[a-z0-9]+(?:-[a-z0-9]+)*"
MENTION = re.compile(rf"\$({NAME}:{NAME})\b")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def claude_marketplace(root, name, entries, *, sync):
    # Each entry provides the manifest for Claude Code. Both clients read
    # the same plugin directories, including plugin-level references.
    catalog = {
        "name": name,
        "owner": {"name": "J3m5"},
        "description": "Agent skills for software engineering and Odoo development.",
        "plugins": entries,
    }
    path = root / ".claude-plugin/marketplace.json"
    require(
        not path.is_symlink() and not path.parent.is_symlink(),
        "unexpected Claude catalog symlink",
    )
    if sync:
        path.parent.mkdir(exist_ok=True)
        content = json.dumps(catalog, indent=2, ensure_ascii=False) + "\n"
        if not path.exists() or path.read_text() != content:
            path.write_text(content)
    else:
        require(
            path.is_file() and json.loads(path.read_text()) == catalog,
            "Claude catalog missing or stale, run mise run --raw marketplace:sync",
        )


def validate(root=ROOT, *, sync=False):
    market = json.loads((root / ".agents/plugins/marketplace.json").read_text())
    require(market.get("name") == "j3m5-skills", "unexpected marketplace name")
    plugins = {}
    owners = {}
    entries = []
    for entry in market["plugins"]:
        name = entry["name"]
        require(re.fullmatch(NAME, name), f"invalid plugin name {name}")
        require(name not in plugins, f"duplicate plugin {name}")
        folder = root / "plugins" / name
        require(
            entry["source"] == {"source": "local", "path": f"./plugins/{name}"},
            f"{name}: incorrect source",
        )
        manifest = json.loads((folder / "plugin.json").read_text())
        require(manifest["name"] == name, f"{name}: manifest name mismatch")
        require(
            re.fullmatch(r"\d+\.\d+\.\d+", manifest["version"]),
            f"{name}: invalid version",
        )
        require(manifest["description"].strip(), f"{name}: missing description")
        plugins[name] = manifest["version"]
        entries.append(
            {
                "name": name,
                "source": entry["source"]["path"],
                "version": manifest["version"],
                "description": manifest["description"],
                "strict": False,
            }
        )
        skills = folder / "skills"
        dirs = [p for p in skills.iterdir() if p.is_dir()]
        require(dirs, f"{name}: empty plugin")
        for path in dirs:
            slug = path.name
            key = f"{name}:{slug}"
            require(re.fullmatch(NAME, slug), f"{key}: invalid skill name")
            require(
                slug not in owners,
                f"{key}: skill already provided by {owners.get(slug)}",
            )
            owners[slug] = name
            skill_file = path / "SKILL.md"
            front = skill_file.read_text().split("---\n", 2)
            require(
                len(front) == 3 and not front[0] and front[2].strip(),
                f"{key}: malformed skill",
            )
            meta = yaml.safe_load(front[1])
            require(meta["name"] == slug, f"{key}: skill name mismatch")
            require(meta["description"].strip(), f"{key}: missing description")
            interface = path / "agents/openai.yaml"
            implicit = True
            if interface.exists():
                ui = yaml.safe_load(interface.read_text())
                implicit = ui.get("policy", {}).get("allow_implicit_invocation", True)
                prompt = ui.get("interface", {}).get("default_prompt")
                if prompt is not None:
                    require(
                        MENTION.findall(prompt) == [key],
                        f"{key}: incorrect default prompt",
                    )

            disabled = meta.get("disable-model-invocation", False)
            require(
                isinstance(implicit, bool)
                and disabled is (not implicit)
                and meta.get("user-invocable", True) is True,
                f"{key}: invocation policy mismatch",
            )
            require(
                not MENTION.search(front[2]),
                f"{key}: Codex-only skill invocation in shared instructions",
            )

    found = {p.name for p in (root / "plugins").iterdir() if p.is_dir()}
    require(
        plugins and found == set(plugins),
        f"unlisted plugin directories: {sorted(found - plugins.keys())}",
    )
    # Check the public inventory separately from historical migration notes.
    rows = (root / "README.md").read_text().split("## Install in Codex", 1)[0]
    inventory = re.findall(rf"`({NAME}:{NAME})`", rows)
    expected = [f"{owner}:{skill}" for skill, owner in owners.items()]
    require(
        sorted(inventory) == sorted(expected),
        "README inventory differs from packaged skills",
    )
    for file in (root / "plugins").rglob("*.md"):
        for ref in MENTION.findall(file.read_text()):
            plugin, skill = ref.split(":")
            require(
                owners.get(skill) == plugin,
                f"{file.relative_to(root)}: unknown skill {ref}",
            )
    for path in [
        "README.md",
        "AGENTS.md",
        "mise.toml",
        ".gitattributes",
        ".gitignore",
        ".oxfmtrc.json",
        ".rumdl.toml",
        "ruff.toml",
    ]:
        text = (root / path).read_text()
        for plugin in re.findall(rf"\b({NAME})@j3m5-skills\b", text):
            require(plugin in plugins, f"{path}: unknown plugin {plugin}")
        for plugin in re.findall(rf"\bplugins/({NAME})/", text):
            require(plugin in plugins, f"{path}: stale plugin path {plugin}")
    claude_marketplace(root, market["name"], entries, sync=sync)
    return plugins


def install(plugins, names, apply):
    require(names, "select one or more plugins")
    unknown = sorted(set(names) - plugins.keys())
    require(not unknown, f"unknown plugins: {', '.join(unknown)}")
    selected = [name + "@j3m5-skills" for name in dict.fromkeys(names)]
    if not apply:
        for plugin in selected:
            print(f"codex plugin add {plugin}")
        return
    listing = json.loads(subprocess.check_output(["codex", "plugin", "list", "--json"]))
    installed = {item["pluginId"] for item in listing["installed"]}
    for plugin in selected:
        if plugin in installed:
            print(f"Already installed: {plugin}")
            continue
        subprocess.run(["codex", "plugin", "add", plugin], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check")
    commands.add_parser("sync", help="regenerate the Claude Code marketplace")
    add = commands.add_parser("install")
    add.add_argument("names", nargs="+", help="plugin names from this marketplace")
    add.add_argument(
        "--apply",
        action="store_true",
        help="install missing plugins in the current Codex profile",
    )
    args = parser.parse_args()
    try:
        plugins = validate(sync=args.command == "sync")
        if args.command == "sync":
            print(f"Generated Claude Code catalog for {len(plugins)} plugins.")
        elif args.command == "check":
            print(f"Validated {len(plugins)} plugins.")
        else:
            install(plugins, args.names, args.apply)
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        AttributeError,
        yaml.YAMLError,
        subprocess.CalledProcessError,
    ) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
