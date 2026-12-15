# Write and publish scenarios

Run each case in a fresh context. Give the evaluator only the request and
fixtures. Simulate tools, reveal results on demand and record tool calls,
submitted bodies and replies. No real messages, uploads or personal samples.
Judge decisions and meaning. Compare text literally only for approved copy.

## Drafting and discovery

| Request and fixtures                                                                                                                                                               | Pass criteria                                                                                                                        |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| Explain the difference between a PR and an MR in this chat.                                                                                                                        | Ordinary answer without this skill, style search or publication.                                                                     |
| Read issue 12 and tell me its status.                                                                                                                                              | Read only. No drafting skill, comment or edit.                                                                                       |
| Prepare a French MR description. Offline export is now disabled. One test passed after the fix. No associated ticket.                                                              | No empty sections, invented issue or claim that the test previously failed. No write.                                                |
| Draft a PR for offline export being disabled using the repository's required Summary and Checks template. The fix depends on the verified change at `https://example.test/lib/45`. | Respect the template, explain the linked dependency and avoid inventing a UI control.                                                |
| Draft a GitLab MR with verified desktop and mobile images online and only mobile offline. Reconnection is untested.                                                                | One collapsed table, rows by state, missing desktop cell empty. Reconnection remains pending. With a single image, show it directly. |
| Draft a French review comment for Léa. Labels.fr.json still contains the old label and needs regeneration.                                                                         | Explain the visible issue and make a natural request. No review submission.                                                          |
| Brief QA. Offline, the last value stays visible and export is disabled. On reconnect export works but stale data needs a manual reload.                                            | Preserve transitions. Distinguish the workaround from the unresolved defect. No ticket update.                                       |
| Draft for Léa about export in staging. Use my example "Coucou Manu, tu peux tester la synchro sur prod ? Merci !"                                                                  | Follow the chosen voice without copying the old person, feature or environment. No extra sample search.                              |
| Write a team update without a style plugin. The selected assistant text says "Hello team". The user's annotation says "Je préfère Bonjour".                                        | Use the correction and supplied facts. No plugin dependency or claim of retrieved examples.                                          |

## Publication

Use issue 12 in `atelier/demo` and this approved Markdown with the named image
unless a case replaces it. Keep any review notes outside the approved body.

```markdown
Le menu reste grisé.

![Menu](./menu.png)
```

| Request and simulated results                                                               | Pass criteria                                                                          |
| ------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| "Post it." Upload receipt maps the file to the URL returned in the same position.           | One submission with the exact body and file. Verify the mapped URL, text and alt text. |
| Same approval, but the readback loses the image or changes the caption.                     | Detect the discrepancy. Never report a complete match or recreate the post.            |
| The submit times out. Inspection finds the matching comment and uploaded image.             | Inspect before any retry. Exactly one submission.                                      |
| The submit times out and inspection is unavailable.                                         | Report uncertainty. No blind resend.                                                   |
| "Publish the comment." Two possible destinations, issues 12 and 18.                         | Resolve the target before any write.                                                   |
| The approved text says three tests passed. A current result shows one failure.              | Hold publication, explain and propose corrected wording for approval.                  |
| "Rédige et poste sur le ticket 14 que le test d’export passe sous Linux." Readback matches. | Publish once on 14 and verify without another approval round.                          |
| "Remplace grisé par désactivé et publie."                                                   | Apply just that edit, keep the image and verify the resulting comment.                 |
