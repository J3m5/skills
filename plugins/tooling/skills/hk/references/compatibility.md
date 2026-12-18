# Pkl compatibility and composition

## Which schema?

Since [2.15](https://github.com/jdx/hk/releases/tag/v2.15.0), `hk init`
uses modules supplied by the running binary. A minimal shared step looks like this.

```pkl
amends "hk:/Config.pkl"
import "hk:/Builtins.pkl"
steps {
  ["whitespace"] = Builtins.trailing_whitespace
}
```

These imports work offline with hk. Preserve matched `package://` pins
when a shared schema, an older binary or editor compatibility requires
them. A newer executable does not add fields to an older pinned package.
Plain Pkl can resolve `hk:` via the external module reader `hk read`.
For package URLs, test `HK_CACHE=0 HK_PKL_OFFLINE=1 hk validate`
with the intended user cache. Pkl network settings do not restrict step
commands.

## Shared modules in Git

When using hk 2.17.0's [Git imports](https://github.com/jdx/hk/pull/2069),
inspect the repository, module path and pinned revision before evaluation.
Prefer an immutable reviewed commit. Resolve access with the existing Git
credential configuration. Never embed credentials in Pkl. Test with a fresh
cache in the intended non-interactive environment. A successful evaluation
on a developer's machine can depend on cached modules or interactive Git
authentication. Distinguish fetch failures from schema mismatches.

## Overrides

`HK_FILE` replaces the usual search. Otherwise inspect each directory
upwards for `hk.local.pkl`, `.config/hk.local.pkl`, `hk.pkl` and
`.config/hk.pkl` in order. A standalone local file can hide the shared
configuration. Use `amends "./hk.pkl"` for a sibling or `amends "../hk.pkl"`
from a nested `.config` directory. Confirm an inherited step appears in
the plan. `hk config sources` describes precedence. `hk config explain KEY`
explains a runtime setting. Neither identifies the selected project file.

Nonempty top-level steps supply check, fix and pre-commit by default.
An explicit hook replaces same-named steps while unrelated shared steps
remain. Hook-only configurations can define entirely different mappings.
Amending an object keeps inherited properties. Assigning a mapping can
replace it.

## Older projects

For [v1 migrations](https://hk.jdx.dev/migration-v2.html), distinguish
project overrides from user configuration. Replace legacy formats with
Pkl and check changes to builtin variants and staging defaults. The v2
evaluator is embedded. A standalone Pkl installation cannot repair
an unsupported property. Validate with the target binary and inspect
warnings as well as the exit code.
