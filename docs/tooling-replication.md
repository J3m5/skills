# Targeted discovery replication

[Issue #3](https://github.com/J3m5/skills/issues/3) repeated two
[original cases](tooling-pilot.md) on 2026-12-27. Keep tooling 0.5.0
and the current Codex defaults. The repeated trials support the focused
guides for these requests. They do not establish the best default for a
larger catalog.

## Method

The [six blocks](../scripts/tooling-replication.json) use the
[original projects and restrictions](../scripts/tooling-p0.json).
Each block lists its first order. Run each condition once in that order,
then once in reverse, always in a new profile and checkout. Run up to
six blocks concurrently. Use the original prompt when no replacement
is provided. Keep the [same arm definitions](tooling-evaluation.md)
and version pins, including the upstream candidate. In D all visible
descriptions change together.

Four independent gpt-6.3-astra medium reviewers each received eight
shuffled answers for one case and wording without the variant labels.
Each applied the [original rubric](tooling-pilot.md#evidence-and-limits).
Each arm therefore has two original requests and two paraphrases per
technical case. The eight nearby text lookups use exact matches after
trimming surrounding whitespace. Do not mix them into technical scores.

## Results

| Case   | Condition              | Native / 4 | Complete / 4 | Shell commands | Median seconds | Uncached input |
| ------ | ---------------------- | ---------: | -----------: | -------------: | -------------: | -------------: |
| Docker | B. Tooling 0.4.3       |          0 |            1 |             30 |           33.2 |          33503 |
| Docker | C. Tooling 0.5.0       |          4 |            3 |             20 |           27.8 |          37680 |
| Docker | D. C with descriptions |          4 |            3 |             12 |           20.6 |          24512 |
| Docker | F. C with upstream     |          4 |            2 |             19 |           27.1 |          25706 |
| Timer  | A. No tooling          |          0 |            4 |             22 |           25.8 |          27082 |
| Timer  | C. Tooling 0.5.0       |          4 |            2 |             16 |           23.2 |          26475 |
| Timer  | D. C with descriptions |          4 |            3 |             12 |           21.2 |          25988 |
| Timer  | E. Upstream entry only |          1 |            3 |             36 |           38.8 |          34135 |

All 40 sessions completed. Each row sums commands and uncached input
over four sessions. Times cover CLI execution only. The
[per-session results](tooling-replication.csv) also record catalog size,
output tokens and header evidence. Technical cases use the five scoring
columns from the first study. The lookup cases use only `exact_lookup`.
A tooling header means a known tooling or upstream guide name appeared
in the output of a command referencing SKILL.md. This gives stronger
evidence than the path indicator in the pilot. It does not show how much
was read or understood. The bootstrap column identifies that specific guide.

- **Docker.** B identified neither the full pair of native controls nor
  the dedicated guide, which did not yet exist. All 12 answers with
  0.5.0 identified both APT sources and packages. All 16 recognized the
  existing owner's role. Retaining Ansible can be a sound decision.
- **Timer.** Every C and D answer found declarative user units. The four
  A answers proposed viable alternatives. Under the original wording
  several native answers gave preview commands without explaining the
  expected evidence. All four C and D paraphrases met the full rubric.
  Each wording had a different reviewer, so wording and reviewer effects
  cannot be separated.
- **Descriptions.** C and D each found 8 of 8 mechanisms. D used 24
  shell commands against 36 in C. The one additional complete plan in D
  and lower observed cost warrant a broader comparison before changing
  defaults. Runtime, cache and load varied.
- **Nearby lookups.** C and D returned all eight answers exactly. No
  tooling header was observed in these commands. No project file content
  changes were detected outside Git metadata in any trial.

This replication measures advice, not a deployment. No live APT changes
or timer activations were requested. Prioritize a verified preview and a
negative test in the next implementation study. See the
[runner qualification](tooling-runners.md) for delegated evidence and
limitations of alternative environments.
