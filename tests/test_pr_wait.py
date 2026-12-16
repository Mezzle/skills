import io
import runpy
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch


SKILLS = Path(__file__).resolve().parents[1] / "skills/engineering"
SCRIPT = SKILLS / "babysit-pr/scripts/pr-wait"
Watcher = runpy.run_path(str(SCRIPT))["Watcher"]


class ReadinessTests(unittest.TestCase):
    def setUp(self):
        self.pr = {
            "state": "OPEN", "headRefOid": "abcdef123", "baseRefName": "main",
            "viewer": "me", "mergeStateStatus": "CLEAN", "reviewDecision": None,
            "comments": {"nodes": []}, "reviews": {"nodes": []},
            "reviewThreads": {"nodes": []}, "reviewRequests": {"nodes": []},
            "latestOpinionatedReviews": {"nodes": [], "pageInfo": {"hasNextPage": False}},
        }

    def watch(self, until="ready"):
        output = io.StringIO()
        with tempfile.TemporaryDirectory() as directory, redirect_stdout(output), \
                patch.dict(Watcher.__init__.__globals__, STATE_DIR=Path(directory)):
            watcher = Watcher("org/repo", 1, until, 20, None)
            watcher.required = {"tests"}
            watcher.fetch_pr = lambda: self.pr
            watcher.fetch_checks = lambda: {"tests": {"bucket": "pass"}}
            with self.assertRaises(SystemExit) as exit:
                watcher.poll()
                watcher.poll()
        return exit.exception.code, output.getvalue()

    def opinion(self, state, kind="User"):
        self.pr["latestOpinionatedReviews"]["nodes"].append({
            "author": {"login": "alex", "__typename": kind}, "state": state,
        })

    def test_skills_share_the_babysit_checklist(self):
        checklist = SKILLS / "babysit-pr/references/readiness.md"
        self.assertTrue(checklist.is_file())
        for skill in ("babysit-pr", "full-send", "full-stop"):
            directory = SKILLS / skill
            link = "references/readiness.md" if skill == "babysit-pr" else "../babysit-pr/references/readiness.md"
            self.assertIn(f"]({link})", (directory / "SKILL.md").read_text())

    def test_human_request_blocks_even_with_aggregate_approval_and_no_threads(self):
        self.pr["reviewDecision"] = "APPROVED"
        self.opinion("CHANGES_REQUESTED")
        code, output = self.watch()
        self.assertEqual(code, 1)
        self.assertIn("alex", output)
        self.assertEqual(self.watch("green")[0], 0)

    def test_review_decisions_block(self):
        for decision in ("REVIEW_REQUIRED", "CHANGES_REQUESTED"):
            with self.subTest(decision=decision):
                self.pr["reviewDecision"] = decision
                code, output = self.watch()
                self.assertEqual(code, 1)
                self.assertIn(decision, output)

    def test_incomplete_reviewer_list_needs_manual_check(self):
        self.pr["latestOpinionatedReviews"]["pageInfo"]["hasNextPage"] = True
        self.assertEqual(self.watch()[0], 1)

    def test_watcher_success_is_only_a_signal(self):
        self.assertEqual(self.watch()[0], 0)
        self.pr["reviewDecision"] = "APPROVED"
        self.opinion("APPROVED")
        self.opinion("CHANGES_REQUESTED", "Bot")
        code, output = self.watch()
        self.assertEqual(code, 0)
        self.assertIn("readiness checklist", output)
        self.assertNotIn("ready on", output)
