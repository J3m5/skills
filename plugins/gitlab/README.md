# GitLab CLI and CI

The [GitLab CLI skill](skills/glab/SKILL.md) supports automatic discovery.
The installed CLI provides the full reference via `glab skills get glab`.

Use [GitLab CI](skills/gitlab-ci/SKILL.md) for pipeline authoring and diagnosis.
See [project activation](../../README.md#project-activation) to scope both skills together.

Run `mise run --raw gitlab-test` for CLI behavior against a loopback API,
CI validation and standalone CI skill discovery. Integration tests use
installed tools when available and report skips. Set `GLAB_BIN` and
`GLCI_BIN` to test specific executable paths. Run `mise run --raw plugin-test`
to check the initial catalog, project isolation and explicit invocation.

The [GitLab CI Skill upstream revision](https://gitlab.com/gitlab-org/ci-cd/gitlab-ci-skill/-/tree/c3fb60fa982cf5db3510b8b65300a0f23a3c6e34)
supplies the MIT license, both shell scripts in `skills/gitlab-ci/scripts/` and
`skills/gitlab-ci/tests/verify-auto.sh`. Update these together after reviewing the diff.
The entrypoint, references and Python tests are maintained here.
