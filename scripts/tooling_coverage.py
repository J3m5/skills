"""Locate explicit native mise syntax in the published guides and tagged entry point."""

import re
from pathlib import Path

OFFICIAL = "skills/mise/SKILL.md"
SKILLS = Path(__file__).resolve().parents[1] / "plugins/tooling/skills"
COVERAGE_GROUPS = ("commands", "flags", "sections", "keys")


def candidates(inventory, group):
    if group == "keys":
        # Definitions and placeholders cannot be addressed as literal TOML paths.
        return {
            key
            for key in inventory[group]
            if "*" not in key and not key.startswith("$defs.")
        }
    return set(inventory[group])


def snippets(text, source, links=None):
    """Extract code examples, excluding prose, and collect local reference links."""
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        if line.startswith("```"):
            fence = line[3:].strip() if fence is None else None
            continue
        if fence is None:
            if links is not None:
                links.extend(re.findall(r"\]\(([^):#]+\.md)(?:#[^)]*)?\)", line))
            examples = re.findall(r"`([^`]+)`", line)
        elif fence in ("sh", "bash", "shell", "toml", ""):
            examples = [line.strip()]
        else:
            continue
        for example in examples:
            yield f"{source}:{number}", example


def guide_lines(root):
    """Only follow local Markdown links from the plugin's entry points."""
    root = root.resolve()
    pending = list(root.glob("*/SKILL.md"))
    if not pending:
        raise ValueError("No tooling skills found")
    seen = set()
    while pending:
        path = pending.pop().resolve()
        if path in seen or not path.is_relative_to(root):
            continue
        seen.add(path)
        links = []
        yield from snippets(path.read_text(), path.relative_to(root), links)
        for link in links:
            target = (path.parent / link).resolve()
            if (
                target.is_relative_to(root)
                and "references" in target.relative_to(root).parts
            ):
                pending.append(target)


def mentions(example, inventory):
    """Look for explicit syntax, without interpreting shell or TOML."""
    table = re.fullmatch(r"\[(\[?)([\w-]+(?:\.[^\]]+)?)\](\]?)", example)
    if table and len(table[1]) == len(table[3]):
        key = table[2]
        while key:
            if key in inventory["sections"] or key in inventory["keys"]:
                yield key
            key = key.rpartition(".")[0]
    words = re.sub(r"^(?:[A-Za-z_]\w*=\S+\s+)+", "", example).split()
    if words[:1] != ["mise"]:
        return
    command = "mise"
    aliases = inventory["aliases"]
    # Resolve each alias in its parent scope. A task or executable owns
    # arguments after its name, even if they look like mise options.
    arguments = iter(words[1:])
    for word in arguments:
        if word in ("--", "|", "||", "&&", ";"):
            break
        name, separator, _ = word.partition("=")
        candidate = f"{command} {name}"
        candidate = aliases.get(candidate, candidate)
        if candidate in inventory["commands"]:
            command = candidate
        elif candidate in inventory["flags"]:
            yield candidate
            if not separator and " <" in inventory["flags"][candidate]:
                next(arguments, None)
        elif command in ("mise", "mise run", "mise exec"):
            break
    if command != "mise" or len(words) == 1 or words[1].startswith("-"):
        yield command


def evidence_for(inventory, examples):
    evidence = {}
    for source, example in examples:
        for name in mentions(example, inventory):
            evidence.setdefault(name, set()).add(source)
    return {k: sorted(v) for k, v in sorted(evidence.items())}


def coverage(inventory, root=SKILLS, official=None):
    local = evidence_for(inventory, guide_lines(root))
    upstream = (
        evidence_for(inventory, snippets(official, OFFICIAL))
        if official is not None
        else None
    )
    official_names = (upstream or {}).keys()
    return {
        "evidence": local,
        "official_evidence": upstream,
        "official_only": sorted(official_names - local.keys()),
        "unmentioned": {
            group: sorted(candidates(inventory, group) - local.keys() - official_names)
            for group in COVERAGE_GROUPS
        },
    }
