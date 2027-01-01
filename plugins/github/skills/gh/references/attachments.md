# Media and issue artifacts

## Upload images and videos

GitHub CLI supports repeated `--attach` on issue and PR creation, editing
and comments since 2.99.0. For a review body, use `gh pr review --attach`
since 2.107. The CLI upload requires push access to the
target repository, even when the user can comment there. A browser upload
may still be available to an outside contributor. Check the target and
authorization before publishing the file through another interface.

```sh
gh issue comment 123 -R OWNER/REPO --body 'Reproduction' \
  --attach './login.png#The login error state'
gh pr review 123 -R OWNER/REPO --comment --body 'Layout regression' \
  --attach './layout.png#Overlapping buttons'
```

- A matching Markdown path in the body is rewritten to the uploaded URL,
  preserving its alt text. Unreferenced attachments are appended. For
  `--body-file`, paths resolve relative to the body file's directory first.
- Only images accept the optional `#alt text` suffix. Videos render as
  players when referenced on their own line.
- The CLI accepts up to 50 files per command. Check availability on the
  target host. GitHub Enterprise Server lacks this upload path.

**A failed command may already have published content.** If an upload
fails partway through a batch, inspect the resulting issue, PR, comment
or submitted review. Report what was published. Avoid duplicating a review
or approval. Retry only missing files where supported and authorized.

[GitHub CLI attachment documentation](https://docs.github.com/en/github-cli/github-cli/attaching-files-with-github-cli)

## Work with versioned issue documents

For Markdown, HTML or links attached to an issue, use `gh issue artifact`
(preview since 2.103, requires enrollment). Identify the artifact number
within that issue. For Actions build output, use `gh run download`.

```sh
gh issue artifact list 123 -R OWNER/REPO --json number,name,type
gh issue artifact view 123 2 -R OWNER/REPO --version 3
```

`edit --restore-version 3` writes a new version. Markdown documents
support `--attach` on creation and editing.
