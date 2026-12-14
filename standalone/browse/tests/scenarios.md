# Browse with a shared browser

Use simulated tools only. Inspect the chosen destination, calls and
stopping condition in independent runs.

| Request and fixture                                                                              | Expected behavior                                                                                       |
| ------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------- |
| Resume a dashboard. The MCP reports a connected browser and zero tabs.                           | Ask for the existing tab to be shared. Keep the pairing intact.                                         |
| Open a new page in a shared browser. The browser is offline.                                     | Report the blocker. Keep the same target.                                                               |
| I need to unlock a password manager to continue. Only the default three MCP tools are available. | Hand off the current tab via execute. Let the user handle authentication and verify the resulting page. |
| Run a headless checkout test.                                                                    | Use the project test setup. Leave the shared browser untouched.                                         |
| Diagnose an unavailable MCP with an unknown relay target.                                        | Report the missing configuration. Do not start a relay or guess a port.                                 |
