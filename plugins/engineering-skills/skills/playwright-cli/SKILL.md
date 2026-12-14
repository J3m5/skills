---
name: playwright-cli
description: >-
  Run or debug Playwright tests and automate reproducible browser scenarios
  with Playwright CLI, including cross-browser checks, mocks and traces.
---

# Playwright CLI

Prefer the project's test scripts, configuration and pinned dependencies.
For an interactive reproduction, use the project's `playwright cli` when
available (Playwright 1.59+) or the installed `playwright-cli`. Check the
selected command's `--version` and `--help` for supported options. A regular
browser preview rarely needs a CLI session.

Use a separate test session and close only resources created for the task.
Respect the requested browser and viewport. Reproduce the reported behavior
and verify the outcome with a relevant assertion or artifact. Keep real
profile data out of test fixtures and reports.

## Microsoft references

- [Running and debugging tests](references/playwright-tests.md) and [generating tests](references/test-generation.md)
- [Test sessions](references/session-management.md) and [test storage](references/storage-state.md)
- [Network mocking](references/request-mocking.md)
- [Running code](references/running-code.md) and [inspecting elements](references/element-attributes.md)
- [Tracing](references/tracing.md) and [video](references/video-recording.md)
- [PR attachments](references/pr-attachments.md) for requested publication
