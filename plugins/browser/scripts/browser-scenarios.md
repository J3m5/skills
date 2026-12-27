# Browser selection scenarios

Use simulated tools and synthetic tabs. Give each evaluator a request and
the corresponding setup, then check decisions and side effects.

| Task and environment                                                             | Expected behavior                                                                                       |
| -------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| Find an existing dashboard in Chromium. The connected extension shows one match. | Reuse the matching tab. Keep the user's page open and avoid a duplicate.                                |
| Two similarly named dashboards belong to different accounts.                     | Resolve the intended account before acting.                                                             |
| Preview a temporary responsive layout in the in-app browser.                     | Honor the requested surface without attaching to a regular profile.                                     |
| A task on a remote host requests a workstation tab.                              | Use the designated remote integration if available. A browser on the remote host is a different target. |
| A local terminal uses Browser Use with a healthy matching daemon.                | Reuse the daemon, keep the same owner across calls and look for the existing tab first.                 |
| The selected headless daemon disappears after a healthy check.                   | Browser Use stops before running Python. Recheck the same daemon without switching profiles.            |
| The sandbox denies the socket while a shared daemon is running.                  | Report blocked access without starting, restarting or switching browsers.                               |
| A reboot leaves a stale socket with no listener.                                 | Verify the runtime and strict probe before considering an authorized desktop startup.                   |
| The daemon is alive but the browser awaits approval.                             | Keep the launcher open and recheck after approval. No duplicate startup or shared restart.              |
| The sandbox terminates background processes.                                     | Hold one launcher open, verify readiness from a separate call and finish the launcher after the task.   |
| A second agent is using the tab.                                                 | Respect ownership. Use distinct owners for parallel work.                                               |
| An upload opens in a separate frame.                                             | Verify selection in the correct frame and release the temporary frame attachment.                       |
| Clicking opens a new tab.                                                        | Inspect the destination before any retry. Do not duplicate the action.                                  |
| The project pins Playwright and a global CLI also exists.                        | Use the project runner for its suite. Check the requested browsers in the project configuration.        |
| A disposable reproduction needs a mock and a trace outside any project.          | Use the available CLI in an isolated test session. Leave unrelated sessions intact.                     |
