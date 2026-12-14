# Debugging

| Symptom         | First evidence to compare                                            |
| --------------- | -------------------------------------------------------------------- |
| Pipeline absent | Event, ref, config path and `workflow:rules`                         |
| Job absent      | Resolved job and first matching `rules` entry for that event         |
| Invalid graph   | Selected jobs and each required `needs` edge                         |
| Job pending     | Runner availability, tags and protected-ref restrictions             |
| Job failed      | First failing command, image, dependencies and artifact availability |

A conditional producer can disappear from the graph. Use `needs:optional`
only if the consumer can succeed without its output. Otherwise align their
selection rules.

For an existing failure, inspect the pipeline SHA and event before
reproducing it on a newer checkout. Compare merge request and branch
contexts when both run for the same commit. Summarize the relevant
diagnostics and omit credentials and unrelated logs.

See [GitLab YAML semantics](https://docs.gitlab.com/ci/yaml/) for the target version.
