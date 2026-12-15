# Validation

Run from the owning repository. Use the actual entry file, including for
changes to included fragments. Match the event that matters to the user.

```sh
glci lint -f .gitlab-ci.yml && glci show -f .gitlab-ci.yml --context merge_request
```

For branch pipelines use `--context branch=NAME`. For a merge request with
branch-dependent rules, set `--mr-source` and `--mr-target`. Check the
installed version's help for available contexts.

- `glci merged` explains inheritance before rule evaluation. Inspect only
  the relevant keys. Resolved configuration can include private values.
- `glci show` models job selection. Check the expected jobs by name.
  Missing includes and incomplete event data limit local conclusions.
- [GitLab CI Lint](https://docs.gitlab.com/cli/ci/lint/) submits configuration
  to GitLab. Use it when the intended instance and project are confirmed
  and server validation is within scope. Use `--dry-run --ref BRANCH` for a
  branch simulation. Record any differences between local files and includes
  fetched from the server.
- `glci run --simulate` uses a container engine and dummy artifacts.
  A real job executes project code and can have external effects.

For existing automation, the [verification script](../scripts/verify.sh)
accepts file options before the tier. Invoke it from the project checkout
using the path to the skill, for example
`bash "$SKILL_DIR/scripts/verify.sh" -f config.yml auto`.
The `auto` tier can proceed to container simulation. The `lint` tier can
fall back to GitLab. Set `VALIDATE_BACKEND=glci` to require local linting.
Read diagnostics on failure since exit codes alone do not identify the cause.
