import io
import json
import os
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from tests import FAKE_WORKSPACE

import check
import workspace as ws


def run(argv):
    out = io.StringIO()
    with redirect_stdout(out):
        try:
            ws.main(argv)
            code = 0
        except SystemExit as e:
            code = e.code
    return code, out.getvalue()


class TestWorkspace(unittest.TestCase):
    def setUp(self):
        (FAKE_WORKSPACE / "stories").mkdir(exist_ok=True)
        self.story = FAKE_WORKSPACE / "stories" / "a.md"
        self.story.write_text("v1")
        ws.MANIFEST.write_text(json.dumps({"folders": {"stories": "FOLDER"}, "files": {}}))
        run(["record", "contact.md", "ID0", "2026-12-10T10:00:00.000Z"])  # the fixture's other file

    def tearDown(self):
        ws.MANIFEST.unlink(missing_ok=True)
        self.story.unlink(missing_ok=True)

    def test_new_then_recorded_then_changed(self):
        code, out = run(["status"])
        self.assertIn("new (push)", out)
        self.assertIn("folder=FOLDER", out)
        run(["record", "stories/a.md", "ID1", "2026-12-10T10:00:00.000Z"])
        self.assertIn("in sync", run(["status"])[1])
        self.story.write_text("v2")
        self.assertIn("changed (push)", run(["status"])[1])

    def test_conflict_check(self):
        run(["record", "stories/a.md", "ID1", "2026-12-10T10:00:00.000Z"])
        self.assertEqual(run(["check", "stories/a.md", "2026-12-10T10:00:00.000Z"])[0], 0)
        code, out = run(["check", "stories/a.md", "2026-12-11T09:00:00.000Z"])
        self.assertEqual(code, 1)
        self.assertIn("CONFLICT", out)

    def test_root_reads_environment(self):
        os.environ[ws.ROOT_ENV] = "abc123"
        try:
            self.assertEqual(run(["root"])[1].strip(), "abc123")
        finally:
            del os.environ[ws.ROOT_ENV]


class TestCheck(unittest.TestCase):
    def setUp(self):
        check.errors.clear()

    def test_repo_passes_structure_checks(self):
        master = check.check_master()
        check.check_linkedin(master)
        check.check_stories()
        self.assertEqual(check.errors, [])

    def test_story_structure_is_enforced(self):
        bad = FAKE_WORKSPACE / "bad-story.md"
        bad.write_text("---\nid: other\ntitle: t\n---\n## Situation\nx\n")
        try:
            check.check_story(bad)
        finally:
            bad.unlink()
        text = "\n".join(check.errors)
        for expected in ("doesn't match the filename", "missing 'when'", "'## Result'", "What I did"):
            self.assertIn(expected, text)

    def test_privacy_patterns(self):
        self.assertTrue(check.PHONE_RE.search("call +1.555.010.0000 today"))
        self.assertTrue(check.PHONE_RE.search("(555) 010-0000"))
        self.assertFalse(check.PHONE_RE.search("200–300 hand-built LCAs; ±10–20%; 2023-04-07"))
        self.assertFalse(check.ALLOWED_EMAILS.search("someone" + "@" + "gmail.com"))  # built at runtime
        self.assertTrue(check.ALLOWED_EMAILS.search("noreply@anthropic.com"))


if __name__ == "__main__":
    unittest.main()
