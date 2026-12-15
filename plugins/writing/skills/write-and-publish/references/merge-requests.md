# PR/MR descriptions

Describe the verified behavior at the level the evidence supports.
Avoid inferring a specific UI control or implementation from a functional
requirement. Update stale titles and descriptions when asked. Leave out
abandoned approaches, local tooling, temporary paths and agent coordination
unless they explain a material tradeoff. Omit AI attribution unless
requested or required by the destination.

## Default French structure

Adapt the language and defer to a required repository template.

1. **Contexte**. Explain the problem and resulting behavior in one short
   paragraph. Use a before/after example when useful.
2. **Liens associés**. Place verified links immediately after context. Use
   clickable full URLs with a short explanation of each relationship. Include
   relevant tickets and complementary, dependent or superseded changes across
   repositories. Omit self-links and skip this section if none apply.
3. **Changements**. Group bullets by observable effect or meaningful design
   decision. Avoid a file inventory.
4. **Validation**. Summarize representative results. Group routine checks.
   Include commands, counts or coverage only when requested or material to
   the review. Skip status already visible in CI.
5. **Points restant à valider**. Include only material open checks or
   uncertainties. Reserve `- [ ]` for actionable follow-ups. State limitations
   in prose and use ordinary bullets for completed validation.

## Evidence

Place evidence near the claim. Show a representative input and actual result
for a bug or CLI change. A passing test after a fix alone cannot establish
a prior failure. For performance claims, include measurements, conditions
and variation. Identify revisions or environments when they affect comparison.

For visual changes, compare the same view at the same scale. Retain layout
context for flows or use a short video for interactions. Check captures
against the final revision, remove sensitive data and verify the attachments.

For GitLab screenshots, show one image directly. For several, wrap a single
Markdown table in one collapsed `<details>` block with a descriptive
`<summary>`. Leave blank lines around the table. Use a row per state with
desktop and mobile side by side where applicable. Leave missing cells empty.
