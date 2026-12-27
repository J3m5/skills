"""Read-only comparison of tool releases and their official skill trees."""

import argparse
import json
import re
import subprocess
import sys
from http.client import HTTPException
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

TOOLS = ("mise", "hk", "usage", "pitchfork", "arbitre")
BASE = Path(__file__).with_name("tooling-reviewed.json")


def version(tag):
    if not re.fullmatch(r"v[0-9]+(?:\.[0-9]+){2}", tag):
        raise ValueError("Unexpected version")
    return tag


def fetch(path):
    with urlopen("https://api.github.com/repos/jdx/" + path, timeout=15) as response:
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


def tree(tool, ref):
    query = "?recursive=1" if tool == "mise" else ""
    data = fetch(f"{tool}/git/trees/{quote(ref, safe='')}{query}")
    if data["truncated"] is not False or not isinstance(data["tree"], list):
        raise ValueError("Incomplete tree")
    entries = {}
    for entry in data["tree"]:
        if not isinstance(entry["path"], str) or not entry["path"]:
            raise ValueError("Invalid tree path")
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
    if tag is None:
        release = fetch(f"{tool}/releases/latest")
        if release["draft"] or release["prerelease"]:
            raise ValueError("Expected stable release")
        tag = release["tag_name"]
    version(tag)
    root, stable = tree(tool, tag)
    _, main = tree(tool, "main")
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
    return result


def changes(old, new):
    events = []
    if old["tag"] != new["tag"]:
        events.append("release")
    elif old["tree"] != new["tree"]:
        events.append("same-tag-tree-changed")
    for key in ("skills", "main_skills", "docs"):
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
            url = f"https://github.com/jdx/{tool}"
            results[tool] = {
                "reviewed": old,
                "observed": new,
                "events": events,
                "release": f"{url}/releases/tag/{new['tag']}",
                "compare": f"{url}/compare/{old['tag']}...{new['tag']}",
                "main": f"{url}/tree/main"
                if tool == "mise"
                else f"{url}/tree/main/skills",
            }
            if events and code == 0:
                code = 3
        except (HTTPException, OSError, ValueError, KeyError, TypeError) as error:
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


def mise_inventory(repo, tag):
    ref = "refs/tags/" + version(tag)

    def git(*args):
        try:
            return subprocess.check_output(
                ["git", "--no-lazy-fetch", "-C", repo, *args], text=True
            )
        except subprocess.CalledProcessError as error:
            raise ValueError(f"git {args[0]} failed for {tag}") from error

    paths = git("ls-tree", "-rz", "--name-only", ref, "--", "docs").split("\0")
    pages = {path for path in paths if path.endswith(".md")}
    headings = git(
        "grep",
        "--no-heading",
        "--no-break",
        "--no-line-number",
        "--no-column",
        "--no-color",
        "-zE",
        r"^# `mise [^`]+`$",
        ref,
        "--",
        "docs/cli/*.md",
    )
    commands = set()
    command_pages = set()
    for line in headings.splitlines():
        path, heading = line.split("\0")
        command_pages.add(path.removeprefix(ref + ":"))
        commands.add(heading.removeprefix("# `").removesuffix("`"))
    if not command_pages <= pages:
        raise ValueError("Unexpected CLI page in mise inventory")
    pages -= command_pages
    schema = json.loads(git("cat-file", "blob", ref + ":schema/mise.json"))
    if not commands or not pages or not schema["properties"] or not schema["$defs"]:
        raise ValueError("Incomplete mise inventory")
    sections = set(schema["properties"])
    return {
        "commands": commands,
        "pages": pages,
        "sections": sections,
        "keys": set(schema_keys(schema)) - sections,
    }


def mise_diff(repo, old, new):
    before = mise_inventory(repo, old)
    after = mise_inventory(repo, new)
    return {
        "from": old,
        "to": new,
        "changelog": f"https://github.com/jdx/mise/blob/{new}/CHANGELOG.md",
        "changes": {
            group: {
                "added": sorted(after[group] - before[group]),
                "removed": sorted(before[group] - after[group]),
            }
            for group in before
        },
    }


def main(args=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    parser.add_argument(
        "--mise-diff",
        nargs=3,
        metavar=("REPO", "FROM", "TO"),
        help="compare documented commands, pages and schema keys at two local mise tags",
    )
    args = parser.parse_args(args)
    if args.mise_diff:
        try:
            report = mise_diff(*args.mise_diff)
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
            print(f"Incomplete mise comparison: {error}", file=sys.stderr)
            return 2
        groups = report["changes"]
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print("mise", report["from"], "->", report["to"], report["changelog"])
            for group, delta in groups.items():
                for action, names in delta.items():
                    if names:
                        print(group, action)
                        for name in names:
                            print(" ", name)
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
