"""Compare releases, official skills and native mise capabilities without changing the baseline."""

import argparse
import json
import re
import subprocess
import sys
from http.client import HTTPException
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

from tooling_coverage import COVERAGE_GROUPS, OFFICIAL, candidates, coverage

HERDR = {
    "herdr-core": "crates/herdr-core/src/SKILL.md",
    "herdr-app": "src/SKILL.md",
}
TOOLS = ("mise", "hk", "usage", "pitchfork", "arbitre", *HERDR)
VERSION = re.compile(r"v[0-9]+(?:\.[0-9]+){2}")
BASE = Path(__file__).with_name("tooling-reviewed.json")


def version(tag):
    if not VERSION.fullmatch(tag):
        raise ValueError("Unexpected version")
    return tag


def repository(tool):
    return f"herdrdev/{tool}" if tool in HERDR else f"jdx/{tool}"


def fetch(path):
    tool, endpoint = path.split("/", 1)
    url = f"https://api.github.com/repos/{repository(tool)}/{endpoint}"
    with urlopen(url, timeout=15) as response:
        return json.load(response)


def digest(value):
    if not re.fullmatch("[a-f0-9]{40}", value):
        raise ValueError("Invalid tree digest")
    return value


def plugin_inventory(entries):
    """Track complete plugin directories, including hooks and bundled guides."""
    by_path = {entry["path"]: entry for entry in entries}
    plugins = {}
    for path, entry in by_path.items():
        name = path.split("/")[-1]
        if name not in ("marketplace.json", "plugin.json"):
            continue
        if entry["type"] != "blob" or entry["mode"] not in ("100644", "100755"):
            raise ValueError("Unexpected plugin manifest")
        blob = digest(entry["sha"])
        if name == "marketplace.json":
            plugins[path] = blob
            continue
        parent = path.split("/")[:-1]
        if parent and parent[-1].startswith(".") and parent[-1].endswith("-plugin"):
            parent.pop()
        root = by_path.get("/".join(parent))
        if not root or root["type"] != "tree":
            raise ValueError("Missing plugin directory")
        plugins[path] = digest(root["sha"])
    return plugins


def latest_tag(tool):
    if tool in HERDR:
        # Herdr publishes Git tags without corresponding GitHub Releases.
        refs = fetch(f"{tool}/git/matching-refs/tags/v")
        tags = []
        for row in refs:
            ref = row["ref"]
            if not isinstance(ref, str) or not ref.startswith("refs/tags/v"):
                raise ValueError("Unexpected tag reference")
            tag = ref.removeprefix("refs/tags/")
            if VERSION.fullmatch(tag):
                tags.append(tag)
        return max(
            tags,
            key=lambda tag: tuple(map(int, tag[1:].split("."))),
        )
    release = fetch(f"{tool}/releases/latest")
    if release["draft"] or release["prerelease"]:
        raise ValueError("Expected stable release")
    return release["tag_name"]


def tree(tool, ref):
    query = "?recursive=1" if tool == "mise" or tool in HERDR else ""
    data = fetch(f"{tool}/git/trees/{quote(ref, safe='')}{query}")
    if data["truncated"] is not False or not isinstance(data["tree"], list):
        raise ValueError("Incomplete tree")
    entries = {}
    for entry in data["tree"]:
        if not isinstance(entry["path"], str) or not entry["path"]:
            raise ValueError("Invalid tree path")
        if entry["path"] == HERDR.get(tool):
            if entry["type"] != "blob" or entry["mode"] not in ("100644", "100755"):
                raise ValueError("Unexpected manual type")
            entries["manual"] = digest(entry["sha"])
        if entry["path"] in ("skills", "docs"):
            if entry["type"] != "tree":
                raise ValueError("Unexpected upstream layout")
            entries[entry["path"]] = digest(entry["sha"])
    if tool == "mise":
        if "docs" not in entries:
            raise ValueError("Incomplete mise source")
        entries["plugins"] = plugin_inventory(data["tree"])
    return digest(data["sha"]), entries


def snapshot(tool, tag=None):
    tag = version(latest_tag(tool) if tag is None else tag)
    root, stable = tree(tool, tag)
    _, main = tree(tool, "master" if tool in HERDR else "main")
    result = {
        "tag": tag,
        "tree": root,
        "skills": stable.get("skills"),
        "main_skills": main.get("skills"),
    }
    if tool == "mise":
        result["docs"] = stable["docs"]
        result["plugins"] = stable["plugins"]
        result["main_plugins"] = main["plugins"]
    if tool in HERDR:
        result["manual"] = stable.get("manual")
        result["main_manual"] = main.get("manual")
    return result


def changes(old, new):
    events = []
    if old["tag"] != new["tag"]:
        events.append("release")
    elif old["tree"] != new["tree"]:
        events.append("same-tag-tree-changed")
    for key in ("skills", "main_skills", "docs", "manual", "main_manual"):
        if old.get(key) != new.get(key):
            action = (
                "added"
                if old.get(key) is None
                else "removed"
                if new.get(key) is None
                else "changed"
            )
            events.append(f"{key}-{action}")
    for key in ("plugins", "main_plugins"):
        if key not in new:
            continue
        before, after = old[key], new[key]
        for path in sorted(before.keys() | after.keys()):
            if path not in before:
                events.append(f"{key}-added {path}")
            elif path not in after:
                events.append(f"{key}-removed {path}")
            elif before[path] != after[path]:
                events.append(f"{key}-changed {path}")
    return events


def compare(baseline):
    results = {}
    code = 0
    for tool in TOOLS:
        try:
            old = baseline[tool]
            new = snapshot(tool)
            if tool == "mise":
                for field in ("plugins", "main_plugins"):
                    if not isinstance(old[field], dict) or not isinstance(
                        new[field], dict
                    ):
                        raise TypeError("Expected plugin inventory mappings")
                    for sha in old[field].values():
                        digest(sha)
            events = changes(old, new)
            url = f"https://github.com/{repository(tool)}"
            branch = "master" if tool in HERDR else "main"
            review_path = "/skills" if tool not in HERDR and tool != "mise" else ""
            results[tool] = {
                "reviewed": old,
                "observed": new,
                "events": events,
                "release": f"{url}/tree/{new['tag']}"
                if tool in HERDR
                else f"{url}/releases/tag/{new['tag']}",
                "compare": f"{url}/compare/{old['tag']}...{new['tag']}",
                "main": f"{url}/tree/{branch}{review_path}",
            }
            if events and code == 0:
                code = 3
        except (
            HTTPException,
            OSError,
            ValueError,
            KeyError,
            TypeError,
        ) as error:
            results[tool] = {
                "error": type(error).__name__,
                "status": getattr(error, "code", None),
            }
            code = 2
    return code, results


def schema_keys(node, prefix=""):
    """Keep shared definitions separate. Collapse alternatives and dynamic keys."""
    if isinstance(node, list):
        for variant in node:
            yield from schema_keys(variant, prefix)
    elif isinstance(node, dict):
        for field, value in node.items():
            if field in ("properties", "$defs"):
                base = prefix if field == "properties" else prefix + "$defs."
                for name, child in value.items():
                    yield base + name
                    yield from schema_keys(child, base + name + ".")
            elif field == "patternProperties":
                for child in value.values():
                    yield from schema_keys(child, prefix + "*.")
            elif field in ("additionalProperties", "items"):
                yield from schema_keys(value, prefix + "*.")
            elif field in ("oneOf", "anyOf", "allOf"):
                yield from schema_keys(value, prefix)


def cli_inventory(lines, ref, pages):
    """Use generated Usage reference pages without running a tagged binary."""
    commands, aliases, flags = {}, {}, {}
    by_page = {}
    expected_flags = set()
    named_flags = set()
    flagged = set()

    def alias(name, target):
        if name in aliases:
            raise ValueError(f"Duplicate alias: {name}")
        aliases[name] = target

    for line in lines.splitlines():
        path, text = line.split("\0")
        path = path.removeprefix(ref + ":")
        if path not in pages:
            raise ValueError(f"Unknown CLI page: {path}")
        if text.startswith("# "):
            name = text.removeprefix("# `").removesuffix("`")
            if name in commands or path in by_page:
                raise ValueError(f"Ambiguous CLI page: {path}")
            by_page[path] = name
            commands[name] = path
            continue
        command = by_page[path]
        if text.removeprefix("- ").startswith("**Usage:"):
            if "[FLAGS]" in text:
                expected_flags.add(command)
            for name in re.findall(r"(?<![\w-])--?[\w-]*\w", text):
                named_flags.add(f"{command} {name}")
            continue
        if text.startswith("- **Aliases:"):
            parent = command.rsplit(" ", 1)[0]
            if not re.fullmatch(r"- \*\*Aliases:\*\* `[\w-]+`(?:, `[\w-]+`)*", text):
                raise ValueError(f"Unknown alias declaration: {path}")
            for spelling in re.findall(r"`([\w-]+)`", text):
                alias(f"{parent} {spelling}", command)
            continue
        match = re.match(
            r"^- \*\*`((?:(-\w) )?(--[\w-]+|-\w)(?:[ \[][^`]*)?)`\*\*(?: |$)", text
        )
        if not match:
            raise ValueError(f"Unknown flag declaration: {path}")
        spec, short, name = match.groups()
        flag = f"{command} {name}"
        if flag in flags:
            raise ValueError(f"Duplicate flag: {flag}")
        flags[flag] = spec
        if name != "--help":
            flagged.add(command)
        if short:
            alias(f"{command} {short}", flag)
    if expected_flags - flagged:
        raise ValueError(
            f"Missing flag declarations: {sorted(expected_flags - flagged)}"
        )
    for flag in named_flags:
        if aliases.get(flag, flag) not in flags:
            raise ValueError(f"Undocumented flag in usage: {flag}")
    if aliases.keys() & (commands.keys() | flags):
        raise ValueError("Ambiguous CLI alias")
    return {"commands": commands, "aliases": aliases, "flags": flags}


def mise_inventory(repo, tag):
    ref = "refs/tags/" + version(tag)

    def git(*args):
        try:
            return subprocess.check_output(
                ["git", "--no-lazy-fetch", "-C", repo, *args], text=True
            )
        except subprocess.CalledProcessError as error:
            raise ValueError(f"git {args[0]} failed for {tag}") from error

    paths = git("ls-tree", "-rz", "--name-only", ref, "--", "docs", OFFICIAL).split(
        "\0"
    )
    pages = {
        path for path in paths if path.startswith("docs/") and path.endswith(".md")
    }
    lines = git(
        "grep",
        "--no-heading",
        "--no-break",
        "--no-line-number",
        "--no-column",
        "--no-color",
        "-zE",
        r"^# `mise( [^`]+)?`$|^(- )?[*][*]Usage:|^- [*][*](Aliases:|`-)",
        ref,
        "--",
        "docs/cli/*.md",
    )
    cli = cli_inventory(lines, ref, pages)
    pages -= set(cli["commands"].values())
    schema = json.loads(git("cat-file", "blob", ref + ":schema/mise.json"))
    if (
        not cli["commands"]
        or not pages
        or not schema["properties"]
        or not schema["$defs"]
    ):
        raise ValueError("Incomplete mise inventory")
    sections = set(schema["properties"])
    official = (
        git("cat-file", "blob", ref + ":" + OFFICIAL) if OFFICIAL in paths else None
    )
    return {
        **cli,
        "pages": pages,
        "sections": sections,
        "keys": set(schema_keys(schema)) - sections,
    }, official


def inventory_report(repo, tag):
    inventory, official = mise_inventory(repo, tag)
    return {
        "tag": tag,
        "inventory": {
            key: value if isinstance(value, dict) else sorted(value)
            for key, value in inventory.items()
        },
        **coverage(inventory, official=official),
    }


def print_inventory(report):
    inventory = report["inventory"]
    missing = report["unmentioned"]
    print("mise", report["tag"], "explicit guide mentions")
    if report["official_evidence"] is None:
        print("No official guide at", OFFICIAL)
    print("Official only:", ", ".join(report["official_only"]) or "none")
    for group in COVERAGE_GROUPS:
        total = len(candidates(inventory, group))
        print(group, total - len(missing[group]), "/", total)
    print("Unmentioned sections:", " ".join(missing["sections"]))
    print(
        "Command mentions (+ found, ? unmentioned) and unmentioned flags on matched commands"
    )
    options = {}
    for item in missing["flags"]:
        command, flag = item.rsplit(" ", 1)
        if flag != "--help":
            options.setdefault(command, []).append(flag)
    for command in sorted(inventory["commands"]):
        marker = "?" if command in missing["commands"] else "+"
        print(marker, command, *(options.get(command, []) if marker == "+" else []))


def diff_names(group, items):
    if group == "aliases":
        return {f"{name} -> {target}" for name, target in items.items()}
    return set(items)


def mise_diff(repo, old, new):
    before, _ = mise_inventory(repo, old)
    after, official = mise_inventory(repo, new)
    review = coverage(after, official=official)
    changes = {}
    for group in before:
        previous = diff_names(group, before[group])
        current = diff_names(group, after[group])
        changes[group] = {
            "added": sorted(current - previous),
            "removed": sorted(previous - current),
        }
    return {
        "from": old,
        "to": new,
        "changelog": f"https://github.com/jdx/mise/blob/{new}/CHANGELOG.md",
        "changes": changes,
        "official_only": sorted(
            name
            for name in review["official_only"]
            if any(name in delta["added"] for delta in changes.values())
        ),
        "unmentioned": {
            group: sorted(
                set(changes[group]["added"]).intersection(review["unmentioned"][group])
            )
            for group in COVERAGE_GROUPS
        },
    }


def print_diff(report):
    print("mise", report["from"], "->", report["to"], report["changelog"])
    print("? = no explicit guide mention, @ = official guide only")
    for group, delta in report["changes"].items():
        for action, names in delta.items():
            if not names:
                continue
            print(group, action)
            for name in names:
                marker = " "
                if action == "added":
                    if name in report["official_only"]:
                        marker = "@"
                    elif name in report["unmentioned"].get(group, ()):
                        marker = "?"
                print(" " + marker, name)


def main(args=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--mise-inventory",
        nargs=2,
        metavar=("REPO", "TAG"),
        help="compare documented mise capabilities with local guide mentions",
    )
    mode.add_argument(
        "--mise-diff",
        nargs=3,
        metavar=("REPO", "FROM", "TO"),
        help="compare documented commands, aliases, flags, pages and schema paths at two local tags",
    )
    args = parser.parse_args(args)
    if args.mise_inventory or args.mise_diff:
        try:
            if args.mise_inventory:
                report = inventory_report(*args.mise_inventory)
                if args.json:
                    print(json.dumps(report, indent=2, sort_keys=True))
                else:
                    print_inventory(report)
                return 0
            report = mise_diff(*args.mise_diff)
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
            print(f"Incomplete mise comparison: {error}", file=sys.stderr)
            return 2
        groups = report["changes"]
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print_diff(report)
        return 3 if any(any(delta.values()) for delta in groups.values()) else 0
    try:
        baseline = json.loads(BASE.read_text())
    except (OSError, ValueError):
        print("Cannot read the review baseline", file=sys.stderr)
        return 2
    code, results = compare(baseline)
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for tool, item in results.items():
            if "error" in item:
                print(tool, "incomplete", item["error"], item["status"] or "")
            else:
                print(
                    tool,
                    item["reviewed"]["tag"],
                    "->",
                    item["observed"]["tag"],
                    ", ".join(item["events"]) or "unchanged",
                )
                if item["events"]:
                    print(
                        item["compare"] if "release" in item["events"] else item["main"]
                    )
    return code


if __name__ == "__main__":
    sys.exit(main())
