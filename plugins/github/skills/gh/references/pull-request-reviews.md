# Inline PR reviews

Anchor a finding to the reviewed head SHA and a line in that diff.
Use `RIGHT` for the new file and `LEFT` for a removed line. If the head
changes, recheck the finding and its anchor before posting.

The [helper](../scripts/post_inline_comment.py) writes to GitHub in every
mode, including pending reviews. For a local draft, keep the text local.
When authorized to publish immediately, run from the skill directory
with `REVIEWED_SHA` set to the commit actually reviewed.

```sh
python3 scripts/post_inline_comment.py --repo OWNER/REPO --pr 123 \
  --mode immediate --commit "$REVIEWED_SHA" \
  --path src/example.py --line 42 --side RIGHT --body 'Comment text'
```

For a batch, `pending-create` takes the same commit and a `--comments-file`
JSON array. Each entry contains `path`, `body`, `line` and `side`, with
optional `start_line` and `start_side`. The commit belongs to the review.
`pending-submit` needs the returned review ID and the intended event.
`reply` takes the top-level review comment ID.

If a write times out, check existing comments or pending reviews before
retrying to avoid duplicate posts.
