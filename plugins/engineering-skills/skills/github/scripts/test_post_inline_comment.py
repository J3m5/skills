import io
import json
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

import post_inline_comment as comments


class PostInlineCommentTests(unittest.TestCase):
    def invoke(self, *args, timeout=False):
        argv = ["post_inline_comment.py", "--repo", "owner/repo", "--pr", "42", *args]
        with (
            patch.object(sys, "argv", argv),
            patch.object(comments.subprocess, "run") as run,
            redirect_stdout(io.StringIO()),
            redirect_stderr(io.StringIO()) as stderr,
        ):
            if timeout:
                run.side_effect = subprocess.TimeoutExpired("gh api", 60)
            else:
                run.return_value = subprocess.CompletedProcess([], 0, "{}", "")
            status = comments.main()
        return status, run, stderr.getvalue()

    def test_missing_anchor_never_posts(self):
        for mode in ("pending-create", "immediate"):
            with self.subTest(mode=mode):
                status, run, message = self.invoke(
                    "--mode",
                    mode,
                    "--body",
                    "Review",
                    "--path",
                    "foo.py",
                    "--line",
                    "42",
                )
                self.assertEqual(status, 2)
                self.assertIn("--commit", message)
                run.assert_not_called()

    def test_immediate_anchors_removed_line_to_reviewed_commit(self):
        status, run, _ = self.invoke(
            "--mode",
            "immediate",
            "--commit",
            "abc",
            "--path",
            "foo.py",
            "--line",
            "42",
            "--side",
            "LEFT",
            "--body",
            "À vérifier",
        )
        self.assertEqual(status, 0)
        run.assert_called_once()
        self.assertEqual(
            run.call_args.args[0],
            [
                "gh",
                "api",
                "-X",
                "POST",
                "repos/owner/repo/pulls/42/comments",
                "--input",
                "-",
            ],
        )
        self.assertEqual(
            json.loads(run.call_args.kwargs["input"]),
            {
                "commit_id": "abc",
                "path": "foo.py",
                "line": 42,
                "side": "LEFT",
                "body": "À vérifier",
            },
        )

    def test_default_review_remains_pending(self):
        status, run, _ = self.invoke(
            "--commit", "abc", "--path", "foo.py", "--line", "42", "--body", "Draft"
        )
        self.assertEqual(status, 0)
        run.assert_called_once()
        self.assertIn("repos/owner/repo/pulls/42/reviews", run.call_args.args[0])
        self.assertEqual(
            json.loads(run.call_args.kwargs["input"]),
            {
                "commit_id": "abc",
                "comments": [
                    {"path": "foo.py", "line": 42, "side": "RIGHT", "body": "Draft"}
                ],
            },
        )

    def test_timeout_does_not_repeat_a_write(self):
        status, run, _ = self.invoke(
            "--mode", "reply", "--comment-id", "123", "--body", "Reply", timeout=True
        )
        self.assertEqual(status, 124)
        run.assert_called_once()
        self.assertIn(
            "repos/owner/repo/pulls/42/comments/123/replies", run.call_args.args[0]
        )

    def test_submit_requires_explicit_event(self):
        status, run, _ = self.invoke("--mode", "pending-submit", "--review-id", "7")
        self.assertEqual(status, 2)
        run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
