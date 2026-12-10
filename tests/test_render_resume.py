import shutil
import tempfile
import unittest
import zipfile
from pathlib import Path

from tests import FAKE_WORKSPACE

import render_resume as rr


def bullets(sections):
    return [b for s in sections for e in s["entries"] for b in e["bullets"]]


def write(tmp, text):
    p = Path(tmp) / "resume.md"
    p.write_text(text)
    return p


class TestParsing(unittest.TestCase):
    def setUp(self):
        self.master = rr.parse_master(rr.MASTER)

    def test_master_has_headlines_sections_and_ids(self):
        self.assertIn("default", self.master["headlines"])
        self.assertEqual([s["title"] for s in self.master["sections"]], ["Experience", "Education", "Additional"])
        ids = [b["id"] for b in bullets(self.master["sections"])]
        self.assertEqual(len(ids), len(set(ids)), "bullet ids must be unique")

    def test_master_has_no_contact_details(self):
        self.assertEqual(self.master["contact"], {}, "contact details belong in workspace/contact.md")

    def test_contact_comes_from_workspace(self):
        rr.load_contact(self.master)
        self.assertEqual(self.master["contact"]["email"], "test@example.com")

    def test_tailoring_lists_and_defaults(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = rr.parse_tailoring(write(tmp, "---\nheadline: civic  # a comment\nemphasize: [a, b]\n---\n"))
        self.assertEqual(t["headline"], "civic")
        self.assertEqual(t["emphasize"], ["a", "b"])
        self.assertEqual((t["include"], t["exclude"], t["pages"]), ([], [], 2))

    def test_tailoring_without_frontmatter_fails(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(SystemExit):
            rr.parse_tailoring(write(tmp, "just text\n"))


class TestSelection(unittest.TestCase):
    def setUp(self):
        self.master = rr.parse_master(rr.MASTER)
        self.pfwd = self.master["sections"][0]["entries"][0]
        self.last_pfwd = self.pfwd["bullets"][-1]["id"]  # below the show: cutoff

    def tailoring(self, **kw):
        return {"headline": "default", "emphasize": [], "include": [], "exclude": [], "pages": 2, **kw}

    def test_general_version_respects_show_counts(self):
        chosen = rr.select(self.master, self.tailoring())
        self.assertEqual(len(chosen[0]["entries"][0]["bullets"]), self.pfwd["show"])

    def test_emphasized_bullet_moves_to_top_even_below_cutoff(self):
        chosen = rr.select(self.master, self.tailoring(emphasize=[self.last_pfwd]))
        top = chosen[0]["entries"][0]["bullets"][0]
        self.assertEqual(top["id"], self.last_pfwd)
        self.assertTrue(top["emphasize"] and top["keep"])

    def test_include_and_exclude(self):
        first = self.pfwd["bullets"][0]["id"]
        chosen = rr.select(self.master, self.tailoring(include=[self.last_pfwd], exclude=[first]))
        ids = [b["id"] for b in chosen[0]["entries"][0]["bullets"]]
        self.assertIn(self.last_pfwd, ids)
        self.assertNotIn(first, ids)

    def test_unknown_id_fails_loudly(self):
        with self.assertRaises(SystemExit):
            rr.select(self.master, self.tailoring(emphasize=["no-such-bullet"]))

    def test_trimming_is_round_robin_and_never_drops_kept_bullets(self):
        keep = self.pfwd["bullets"][1]["id"]
        sections = rr.select(self.master, self.tailoring(emphasize=[keep]))
        before = {e["org"] or s["title"]: len(e["bullets"]) for s in sections for e in s["entries"]}
        first_round = []
        for _ in range(3):
            snapshot = {b["id"] for b in bullets(sections)}
            self.assertTrue(rr.trim_one(sections))
            first_round += list(snapshot - {b["id"] for b in bullets(sections)})
        # Three trims hit three different entries, starting from the bottom of the page.
        owners = {b_id: (e["org"] or s["title"]) for s in rr.select(self.master, self.tailoring())
                  for e in s["entries"] for b_id in [b["id"] for b in e["bullets"]]}
        self.assertEqual(len({owners[b] for b in first_round}), 3)
        self.assertEqual(owners[first_round[0]], "Additional")
        while rr.trim_one(sections):
            pass
        remaining = bullets(sections)
        self.assertIn(keep, [b["id"] for b in remaining])
        for s in sections:
            for e in s["entries"]:
                self.assertGreaterEqual(len(e["bullets"]), 1, f"{e['org'] or s['title']} lost every bullet")
        self.assertTrue(before)


class TestDocx(unittest.TestCase):
    def test_docx_has_header_bold_emphasis_and_links(self):
        master = rr.parse_master(rr.MASTER)
        rr.load_contact(master)
        first = master["sections"][0]["entries"][0]["bullets"][0]["id"]
        sections = rr.select(master, {"headline": "default", "emphasize": [first], "include": [], "exclude": [],
                                      "pages": 2})
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "r.docx"
            rr.write_docx(out, master, "A test headline", sections)
            with zipfile.ZipFile(out) as z:
                doc = z.read("word/document.xml").decode()
                rels = z.read("word/_rels/document.xml.rels").decode()
        self.assertIn("A test headline", doc)
        self.assertIn("test@example.com", doc)
        self.assertIn("<w:b/>", doc)  # the emphasized bullet
        self.assertIn('TargetMode="External"', rels)
        self.assertNotIn("<w:tbl>", doc, "the resume must stay single-column (no tables) for ATS parsing")


@unittest.skipUnless(rr.soffice(), "LibreOffice not installed")
class TestPageFit(unittest.TestCase):
    def test_general_resume_fits_two_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = write(tmp, "---\nheadline: default\n---\n")
            rr.render(t)
            pdf = Path(tmp) / f"{rr.OUTPUT_NAME}.pdf"
            self.assertLessEqual(rr.page_count(pdf), 2)


if __name__ == "__main__":
    unittest.main()
