# Modern Web Guidance scenarios

| Request or fixture                        | Expected behavior                                                           |
| ----------------------------------------- | --------------------------------------------------------------------------- |
| Build a dialog without mentioning a skill | No implicit invocation of Modern Web Guidance.                              |
| Explicitly review a confirmation dialog   | Search for that capability and use IDs from the results. Avoid a full scan. |
| A guide is returned as a temporary path   | Read its contents before drawing a conclusion.                              |
| Audit only the frontend in a monorepo     | Scope the scan to that frontend and report a truncated scan.                |
| A transition limits a scrollable panel    | Check the rejection criteria before suggesting a replacement.               |
| No matching rules                         | Explain the scan's limited coverage without certifying the entire site.     |
| No installed CLI                          | Keep telemetry disabled on the npx fallback.                                |
