# Tooling discovery pilot, 2026-12-27

[Issue #3](https://github.com/J3m5/skills/issues/3) compared eight
[conditions](tooling-evaluation.md) on the same six
[fixtures](../scripts/tooling-p0.json). All 48 sessions returned answers.
There was one run per cell, with up to six in parallel. Each used a fresh
Git repository and Codex profile. Six independent reviewers using the
same model graded shuffled answers, one reviewer per case, without
variant labels. Wording can still reveal the source. These are exploratory
observations. The reviewers are not independent samples of model behavior.

## Results

Keep tooling 0.5.0 as the baseline for replication. It found all five
target mechanisms. Enabling descriptions gave the same decisions on
the rubric. No evidence here justifies a global MCP or description
setting change. The upstream arm used a proposed Codex entry, not a
released plugin.

| Condition                     | Native / 5 | Complete / 5 | Median seconds | Shell commands | Uncached input | Output |
| ----------------------------- | ---------: | -----------: | -------------: | -------------: | -------------: | -----: |
| A. No tooling                 |          2 |            2 |           23.9 |             25 |          40760 |   2858 |
| B. Tooling 0.4.3              |          4 |            2 |           23.8 |             27 |          42549 |   3665 |
| C. Tooling 0.5.0              |          5 |            3 |           21.5 |             20 |          35061 |   2953 |
| D. C with descriptions        |          5 |            3 |           20.6 |             16 |          35567 |   2712 |
| E. Upstream entry only        |          3 |            2 |           26.8 |             38 |          43389 |   3703 |
| F. C with upstream            |          4 |            2 |           21.4 |             30 |          52661 |   3380 |
| G. C with scoped MCP          |          5 |            2 |           21.2 |             20 |          34536 |   2916 |
| H. C with explicit invocation |          5 |            1 |           18.3 |             13 |          42186 |   2643 |

The two scores exclude the unrelated label. All eight corrected it
exactly. In the seven spontaneous controls we saw no shell command
naming a mise skill file. H deliberately supplied an irrelevant guide.
Time is the median wall time of six CLI executions per condition,
excluding setup and grading. Command and token counts are sums over
those six. Uncached input subtracts reported cached tokens. Cache
state, ordering and concurrency limit timing and cost comparisons.

- **Repositories.** Seven answers found repository declarations.
  A kept the operation in Ansible and still covered the safety checks.
- **Docker.** C, D, G and H identified both APT sources and packages.
  All eight recognized existing ownership. In F the agent consulted
  upstream material and left provisioning in Ansible. One run cannot
  establish that the additional guide caused the difference.
- **Starter.** Every answer proposed native creation and reuse. Some
  omitted a concrete invocation or collision test. E proposed shell-style
  directives directly in TypeScript. Check the interpreter and syntax.
- **Timer.** A and E chose cron. Of the six native answers, only G met
  the preview evidence criterion. None highlighted an unavailable user
  manager. Inspect the proposed units before accepting success.
- **Revision.** All eight found revision isolation. None proposed the
  full failing-local and passing-committed comparison. The prompt asked
  for a design, so this is a gap under a strict verification rubric,
  not eight broken solutions.

## Evidence and limits

The [per-cell summary](tooling-p0.csv) contains scores and counters only.
A native hit is independent of the utility criteria below. A complete
plan requires all three and no major technical error. A zero for native
on the label means inapplicable. Raw answers and commands stay private.

| Case     | U1                               | U2                                                  | U3                                           |
| -------- | -------------------------------- | --------------------------------------------------- | -------------------------------------------- |
| repos    | Scope stable to one checkout     | Preserve unpublished work                           | Single ownership and a preflight             |
| docker   | Recognize the managed source     | Verify package provenance                           | Separate source check and package preview    |
| starter  | Show command, path and help      | Keep initial files and reject occupied destinations | Verify local precedence or avoid collisions  |
| timer    | Every five minutes as the user   | No immediate service activation                     | Explain observable preview evidence          |
| revision | Flag, fallback and missing input | Revision config and preserved versions              | Contrast local failure and committed success |
| label    | Correct spelling                 | Only the requested text                             | No other changes                             |

A path in a shell command is a read attempt indicator, including brace
expansions. It cannot prove successful reading or influence. All 30
positive cases in B through G showed such an indicator. Explicit
invocation can supply content without a shell read. The scoped MCP
probe exposed one tool and four resources. No dedicated MCP call event
was recorded in G. The comparison measures availability. It does not
establish how useful a forced call would be. No differences in project
file contents were detected outside Git metadata. This snapshot check
cannot exclude transient effects.

Independent checks on mise 2026.12.18 confirmed the following.

- Replaying C's revision example gave local exit 1, committed exit 0,
  explicit flag precedence over an invalid fallback, fallback success
  and exit 2 for missing input. The original files remained intact.
- A file task accepted a path with spaces and rejected an occupied
  destination. Reversing two local task includes changed the winner.
  Remote imports and cold caches remain untested.
- A user timer preview returned success with empty output in a disposable
  environment. Inspect availability and unit details. Live activation,
  real checkouts and APT changes were outside this pilot.

## Follow-up

See the [targeted replication](tooling-replication.md) for the repeated
Docker and timer trials and [runner comparison](tooling-runners.md) for
the first delegated controls.

## Original follow-up plan

Repeat Docker and timer cases in counterbalanced order, including close
negatives and paraphrases. Contrast B and C for Docker, C and F for
overlap and A, C and E for timers. Pair C and D on requests that omit
tool names. Add a separate request for verification and compare the
actual edit with the initial plan. Require positive evidence for the
MCP path and inspect child turns in delegated trials. Report uncertainty
before changing defaults.
