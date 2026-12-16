---
name: modern-web-guidance
disable-model-invocation: true
description: >-
  Consult Modern Web Guidance for HTML, CSS, browser APIs, accessibility
  and browser support, or audit a frontend for legacy patterns.
---

# Modern Web Guidance

Use the installed CLI with Node.js 22+. Pass `--telemetry=false` on every
call. If the CLI is unavailable, use npx with the same arguments, e.g.
`npx --yes modern-web-guidance@latest search "confirmation modal dialog" --telemetry=false`.

Search in English for one capability at a time. Retrieve matching IDs
from the results. For multiple guides, separate IDs with commas. If the
CLI returns a temporary path, read the guide there.

```sh
modern-web-guidance search "confirmation modal dialog" --telemetry=false
modern-web-guidance retrieve dialog --telemetry=false
```

For a requested modernization audit, target the relevant source directories.

```sh
modern-web-guidance legacy-scan src --json --telemetry=false
```

Check `truncatedByMaxFiles` and report partial coverage. Only some guides
have scan rules. Review `totalFindings` even on exit code zero. Apply
`keepWhen` and `dropWhen` in context and preserve fallbacks required by
the project's browser targets.
