# Wait for pull request events

Use `gh event listen` (preview since 2.105) for an accessible PR on
`github.com` with an enabled account. Check `gh event listen --help` for
the installed version. For a one-time status request, read the PR directly.

## Wait for a condition

1. Start a listener in a separate process with the PR URL and a deadline.
   This example waits for review feedback or a state change.

   ```sh
   gh event listen --resource https://github.com/OWNER/REPO/pull/123 \
     --event com.github.pull_request.review.submitted.v1 \
     --event com.github.pull_request.state.changed.v1 --timeout 15m
   ```

2. Wait for the listening confirmation on stderr. **Then** read the current
   state in a second command, even if you already checked. Repeat after
   each reconnect. Changes before attachment or during a gap are never replayed.

   ```sh
   gh pr view 123 -R OWNER/REPO --json state,mergedAt,headRefOid,reviewDecision,reviews
   ```

3. Each stdout line is a CloudEvent. Fetch the changed object with
   `gh api "$API_URL"` using its `data.api_url` and verify the requested
   condition. Events can repeat. If waiting for a merge and the PR closes
   unmerged, report that outcome and stop.
4. The listener exits after one event by default. If still waiting, repeat
   from step 1 with the remaining time. Stop your listener once done.
   Exit 8 means the deadline elapsed. Recheck state and report any uncertainty.

## Choose the signal

| Full event type                                         | What to verify                                                                    |
| ------------------------------------------------------- | --------------------------------------------------------------------------------- |
| `com.github.pull_request.review.submitted.v1`           | Review author and outcome. A submission can request changes.                      |
| `com.github.pull_request.comment.created.v1`            | Conversation comment (2.108). Check review threads separately for inline replies. |
| `com.github.pull_request.state.changed.v1`              | Check `mergedAt`. Closure, reopening and draft changes also trigger it.           |
| `com.github.pull_request.head.changed.v1`               | Refresh the head SHA and reassess checks and review anchors.                      |
| `com.github.pull_request.merge_conflict.v1`             | Recheck mergeability on the current head.                                         |
| `com.github.pull_request.check_suite.status.changed.v1` | One suite finished. Read all relevant checks again.                               |

For CI, include head changes if tracking the latest commit. Read
`gh pr checks 123 -R OWNER/REPO --json name,bucket,state,link` after
attachment and each event. Use `--required` for required checks only.
Inspect the buckets even on exit 0. Pending or missing expected checks
leave the result open. A passing suite alone cannot establish success.
Read `headRefOid` again after checking CI and approvals. If it changed,
discard the previous result and evaluate the new head.

## Stream lifetime and fallback

Use `--count N` for a fixed number of events or `--follow` only when
actively consuming the stream. A runner that wakes on process exit can
miss output from a persistent listener.

Listening creates or reuses a subscription for the same PR and event set.
It survives exit and expires after 24 hours. Inspect it with
`gh event subscription list` or `view ID`. Use `create` to subscribe
separately and `gh event listen --subscription ID` without resource or
event flags to reuse it. Avoid deleting a shared subscription.

If streaming is unavailable (including GHE.com and Enterprise Server),
use `gh pr checks 123 --watch` for PR checks, `gh run watch RUN_ID --exit-status`
for a specific Actions run, or spaced reads of the relevant PR state.
With a fine-grained PAT, use `gh run view RUN_ID` in place of `gh run watch`.
Keep the original deadline. Report access errors if the resource itself
is inaccessible.

[GitHub Event Streams](https://docs.github.com/en/integrations/how-tos/using-github-event-streams)
