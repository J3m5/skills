# Validation across layers

Map each public command to the content and decision it covers. Two commands
can both return zero for different reasons. Check which process ran and
whether changing a relevant input forces a new decision.

For each required check, distinguish a declaration in a shared file,
a loaded definition, selection for the input, actual execution and a
verified result. A project may omit the import, a glob may match nothing
or an event may skip a job. Compare the effective task, hook plan and job
report for the same content. Report the first gap and mark unobserved
stages unknown. Keep a verified cache hit distinct from a fresh run.

| Layer    | Probe in an isolated copy                                     | Evidence                                                                           |
| -------- | ------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| Setup    | Remove one required dependency or change a workspace member   | Missing or stale installation is detected even if a store exists                   |
| Task     | Edit a helper, argument or environment input after a warm run | The relevant command executes or the restored output matches the new inputs        |
| Git hook | Stage a failing edit and repair only the working file         | The actual hook sees the staged failure and preserves both versions                |
| Local CI | Compare the plan with the required event, jobs and steps      | A failing required check prevents acceptance even if an outer command returns zero |
| Pre-push | Push a different revision to a local bare remote              | The outgoing commit is checked independently of the current HEAD                   |

Before adding a changed-file script, try a documentation-only edit with
`mise run --affected --affected-base HEAD --affected-json check` when
supported. Tasks without sources may still select the entire graph.
Inspect `hk check --plan --json` if a check hook exists. Keep full
validation for deletions and cross-package effects.

On a clean workspace, run the file checks on a consumer of a local package
before a full build. A successful install can leave exported declarations
missing. Compare the same check after building dependencies. When needed,
prepare those outputs during setup and retest from a new clone.

For intermittent missing files during a parallel scan, trace creation and
removal in an isolated copy. A package manager can briefly probe the
workspace root. Limit any exclusion to the verified pattern and global
scan. Check that explicitly selected paths still catch a real error.

For a suspected false success, compare an ordinary run with a narrowly
uncached one. Recreate the transition from a passing state to a failing
state, then fix only the layer responsible. Preserve useful caching and
test that an identical successful run still benefits. Keep secret scans
independent from reusable validation records.

For performance comparisons, use the same host, inputs and commit. Measure
setup separately. Record the full validation, a warm run and a repeated
push to a new destination ref. Check the hook fired. Confirm a changed
input or failed run prevents reuse. A faster path that omits required
work is a regression.
