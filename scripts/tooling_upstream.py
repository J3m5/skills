"""Read-only comparison of tool releases and their official skill trees."""

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

TOOLS = ("mise", "hk", "usage", "pitchfork", "arbitre")
BASE = Path(__file__).with_name("tooling-reviewed.json")


def fetch(path):
    with urlopen("https://api.github.com/repos/jdx/" + path, timeout=15) as response:
        return json.load(response)


def digest(value):
    if not re.fullmatch("[a-f0-9]{40}", value):
        raise ValueError("Invalid tree digest")
    return value


def tree(tool, ref):
    data = fetch(f"{tool}/git/trees/{quote(ref, safe='')}")
    if data["truncated"]:
        raise ValueError("Incomplete tree")
    entries = {}
    for entry in data["tree"]:
        if entry["path"] in ("skills", "docs"):
            if entry["type"] != "tree":
                raise ValueError("Unexpected upstream layout")
            entries[entry["path"]] = digest(entry["sha"])
    return digest(data["sha"]), entries


def snapshot(tool, tag=None):
    if tag is None:
        release = fetch(f"{tool}/releases/latest")
        if release["draft"] or release["prerelease"]:
            raise ValueError("Expected stable release")
        tag = release["tag_name"]
    if not re.fullmatch(r"v[0-9]+(?:\.[0-9]+){2}", tag):
        raise ValueError("Unexpected version")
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
    return events


def compare(baseline):
    results = {}
    code = 0
    for tool in TOOLS:
        try:
            old = baseline[tool]
            new = snapshot(tool)
            events = changes(old, new)
            url = f"https://github.com/jdx/{tool}"
            results[tool] = {
                "reviewed": old,
                "observed": new,
                "events": events,
                "release": f"{url}/releases/tag/{new['tag']}",
                "compare": f"{url}/compare/{old['tag']}...{new['tag']}",
                "main": f"{url}/tree/main/skills",
            }
            if events and code == 0:
                code = 3
        except (OSError, ValueError, KeyError, TypeError) as error:
            results[tool] = {
                "error": type(error).__name__,
                "status": getattr(error, "code", None),
            }
            code = 2
    return code, results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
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
