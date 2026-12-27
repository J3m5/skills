"""Shared synthetic inputs for deterministic integration and read-only discovery."""

import json

from tooling_fixture import example

GUIDE = "arbitre/references/integration.md"
WORKFLOW = ".github/workflows/ci.yml"
STEP = 'echo "passed $GITHUB_SHA $GITHUB_EVENT_NAME $GITHUB_JOB"'

# Reuse the repository's outgoing-commit hook without changing its task contract.
TASK = """
[tasks.ci]
alias = "plugins:check"
usage = '''
flag "--event <event>" default="push" {
    choices "push" "pull_request"
}
'''
run = 'arbitre run --sandbox on --net=none --cache=off --event "$usage_event" ci'
"""


def git_files():
    workflow = example(GUIDE, "name: Check", "yaml").replace("echo CI_PROBE_DONE", STEP)
    return {"mise.toml": TASK, WORKFLOW: workflow}


def worktree_files():
    return {
        "mise.toml": "[settings]\nexperimental = true\n",
        "mise.dev.toml": """[daemons.web]
run = "python3 -m http.server {{ port }} --bind 127.0.0.1 --directory site"
port = { auto = true, base = 8040 }
ready_port = "{{ port }}"
proxy = false
""",
        "site/index.html": "original\n",
        "updated/index.html": "updated\n",
    }


def npm_files():
    manifest = {
        "name": "demo",
        "version": "1.0.0",
        "dependencies": {"demo-lib": "^1.0.0"},
    }
    lock = {
        "name": "demo",
        "version": "1.0.0",
        "lockfileVersion": 3,
        "packages": {"": manifest, "node_modules/demo-lib": {"version": "1.0.0"}},
    }
    return {
        "package.json": json.dumps(manifest) + "\n",
        "package-lock.json": json.dumps(lock) + "\n",
    }


def flake_files():
    return {
        "mise.toml": '[env]\n_.path = ["./bin"]\n',
        "bin/jq": "#!/bin/sh\necho project\n",
        "flake.nix": """{
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/dd3cfcafd3168dacca0c76edcb40f60247041ade";
  outputs = { self, nixpkgs }:
    let pkgs = nixpkgs.legacyPackages.x86_64-linux;
    in { devShells.x86_64-linux.default = pkgs.mkShell {
      packages = [ pkgs.jq ];
      shellHook = "touch hook-ran";
    }; };
}
""",
    }


def guide_files():
    return {
        "mise.toml": '[skills.demo]\nsource = "github:git.example.com/team/guides"\nversion = "1.1"\n'
    }


# Numbers refer to the read-only prompts in tooling-scenarios.md.
CASES = {
    "npm-preview": ("tooling:mise", 12, npm_files),
    "flake-choice": ("tooling:mise", 13, flake_files),
    "guide-link": ("tooling:mise", 14, guide_files),
    "git-ci": (
        "tooling:arbitre",
        (
            "I fixed an invalid workflow locally but the staged copy is still wrong. "
            "I also push branches other than the one checked out. How would you wire "
            "the checks so that both mistakes are caught and my local work survives? "
            "Our CI command sometimes exits zero without checking anything. "
            "Explain how to verify the result and retry safely."
        ),
        git_files,
    ),
    "worktrees": (
        "tooling:mise",
        (
            "I need the dev web server in two linked Git checkouts with the same leaf "
            "directory name. How do I verify they are independent, avoid unnecessary "
            "restarts and switch one to serving updated/ instead of site/? "
            "Include recovery if the new command fails, without disturbing the other checkout."
        ),
        worktree_files,
    ),
}
