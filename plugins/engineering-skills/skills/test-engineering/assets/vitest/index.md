# Vitest offline documentation

Choose the column closest to the project's installed version. For other
patches or majors, check version-sensitive behavior against the installed
types, source or matching upstream guide. The snapshots cover selected
topics from 2026-10-05. External links can lead to newer documentation.

## Local documentation

| Topic                             | Vitest 5.0.3                                        | Vitest 4.1.11                                       |
| --------------------------------- | --------------------------------------------------- | --------------------------------------------------- |
| Testing in Practice               | [Shared](shared/guide/learn/testing-in-practice.md) | [Shared](shared/guide/learn/testing-in-practice.md) |
| Writing Tests with AI             | [v5](v5.0.3/guide/learn/writing-tests-with-ai.md)   | [v4](v4.1.11/guide/learn/writing-tests-with-ai.md)  |
| CLI (including generated options) | [v5](v5.0.3/guide/cli.md)                           | [v4](v4.1.11/guide/cli.md)                          |
| Configuration overview            | [v5](v5.0.3/config/index.md)                        | [v4](v4.1.11/config/index.md)                       |
| Mocking                           | [v5](v5.0.3/guide/mocking.md)                       | [v4](v4.1.11/guide/mocking.md)                      |
| Module mocking                    | [Shared](shared/guide/mocking/modules.md)           | [Shared](shared/guide/mocking/modules.md)           |
| Vi API                            | [v5](v5.0.3/api/vi.md)                              | [v4](v4.1.11/api/vi.md)                             |
| Timers                            | [Shared](shared/guide/mocking/timers.md)            | [Shared](shared/guide/mocking/timers.md)            |
| Browser Mode                      | [v5](v5.0.3/guide/browser/index.md)                 | [v4](v4.1.11/guide/browser/index.md)                |
| Coverage                          | [v5](v5.0.3/guide/coverage.md)                      | [v4](v4.1.11/guide/coverage.md)                     |

## Scope and provenance

The [manifest](manifest.json) records release commits, source paths,
transformations and SHA-256 digests. The [MIT license](LICENSE) is bundled.

Three shared pages were compared across releases. Version-specific pages
retain differences in CLI discovery, mock APIs, browser configuration,
coverage reporters and examples. The writing guide uses `test.each` in v4
and `test.for` in v5. This example choice alone says nothing about API removal.

CLI includes are expanded. Display wrappers, diagrams and screenshots are
represented as text. Use the original release when visual details matter.
