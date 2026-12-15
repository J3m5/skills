"""Validate the local marketplace or plan a batch of Codex plugin installs."""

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


def validate(root=ROOT):
    market = json.loads((root / ".agents/plugins/marketplace.json").read_text())
    require(market.get("name") == "j3m5-skills", "unexpected marketplace name")
    plugins = {}
    owners = {}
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
            if interface.exists():
                ui = yaml.safe_load(interface.read_text())
                prompt = ui.get("interface", {}).get("default_prompt")
                if prompt is not None:
                    require(
                        MENTION.findall(prompt) == [key],
                        f"{key}: incorrect default prompt",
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
    add = commands.add_parser("install")
    add.add_argument("names", nargs="+", help="plugin names from this marketplace")
    add.add_argument(
        "--apply",
        action="store_true",
        help="install missing plugins in the current Codex profile",
    )
    args = parser.parse_args()
    try:
        plugins = validate()
        if args.command == "check":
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
