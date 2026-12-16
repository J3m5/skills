"""Compare upstream Odoo skill snapshots without changing a checkout."""

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.request import urlopen

PLUGIN = Path(__file__).resolve().parents[1] / "plugins/odoo"
API = "https://api.github.com/repos/odoo/odoo"
SHA = r"[0-9a-f]{40}"


def baseline():
    notes = (PLUGIN / "references/odoo-20.md").read_text()
    pins = set(re.findall(rf"github\.com/odoo/odoo/tree/({SHA})/skills/", notes))
    if len(pins) != 1:
        raise ValueError("Expected one reviewed Odoo revision in odoo-20.md")
    return pins.pop()


def fetch(path):
    with urlopen(API + path, timeout=30) as response:
        return json.load(response)


def snapshot(commit):
    if not re.fullmatch(SHA, commit):
        raise ValueError("Expected a full Odoo commit SHA")
    tree = fetch(f"/git/trees/{commit}:skills?recursive=1")
    if tree.get("truncated") is not False:
        raise ValueError("Incomplete upstream skill tree")
    files = {
        row["path"]: (row["mode"], row["sha"])
        for row in tree["tree"]
        if row["type"] != "tree" and row["path"].startswith("odoo-")
    }
    if not files:
        raise ValueError("No upstream Odoo skills found")
    return files


def changes(before, after):
    for path in sorted(before.keys() | after.keys()):
        if path not in before:
            yield "A", path
        elif path not in after:
            yield "D", path
        elif before[path] != after[path]:
            yield "M", path


def main(args=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--ref", help="compare against this full commit SHA instead of 20.0"
    )
    parser.add_argument(
        "--check", action="store_true", help="exit 1 for upstream changes"
    )
    options = parser.parse_args(args)
    start = baseline()
    end = options.ref or fetch("/commits/20.0")["sha"]
    after = snapshot(end)
    before = after if end == start else snapshot(start)
    diff = list(changes(before, after))
    print(f"Reviewed {start}\nCompared {end}")
    bundled = {d.name for d in (PLUGIN / "skills").iterdir() if d.is_dir()}
    for status, path in diff:
        scope = "bundled" if path.split("/")[0] in bundled else "upstream only"
        print(f"{status} [{scope}] skills/{path}")
    print(f"{len(diff)} upstream file changes")
    return int(bool(diff) and options.check)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Comparison failed: {error}", file=sys.stderr)
        sys.exit(2)
