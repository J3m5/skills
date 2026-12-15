# Media uploads

GitHub CLI supports repeated `--attach` on issue and PR creation, editing
and comments since 2.99.0. The CLI upload requires push access to the
target repository, even when the user can comment there. A browser upload
may still be available to an outside contributor. Check the target and
authorization before publishing the file through another interface.

```sh
gh issue comment 123 -R OWNER/REPO --body 'Reproduction' \
  --attach './login.png#The login error state'
```

- A matching Markdown path in the body is rewritten to the uploaded URL,
  preserving its alt text. Unreferenced attachments are appended. For
  `--body-file`, paths resolve relative to the body file's directory first.
- Only images accept the optional `#alt text` suffix. Videos render as
  players when referenced on their own line.
- The CLI accepts up to 50 files per command. Check availability on the
  target host. GitHub Enterprise Server lacks this upload path.

**A failed command may already have published content.** If an upload
fails partway through a batch, inspect the resulting issue, PR or comment
and report what was published. Retry only missing files on the existing
object when authorized. Never silently drop requested media.

[GitHub CLI attachment documentation](https://docs.github.com/en/github-cli/github-cli/attaching-files-with-github-cli)
