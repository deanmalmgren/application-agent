import tempfile
import unittest
import zipfile
from pathlib import Path

from tests import FAKE_WORKSPACE

import render_letter as rl

LETTER = """---
date: December 10, 2026
recipient: Jane Doe
address: CTO, Acme | 123 Main St | Chicago, IL 60601
salutation: Dear Jane,
---
First paragraph with a "quote" and Dean's apostrophe.

Second paragraph.
"""


class TestLetter(unittest.TestCase):
    def write(self, tmp, text):
        p = Path(tmp) / "final-letter.md"
        p.write_text(text)
        return p

    def test_parse_reads_frontmatter_and_paragraphs(self):
        with tempfile.TemporaryDirectory() as tmp:
            meta, body = rl.parse(self.write(tmp, LETTER))
        self.assertEqual(meta["salutation"], "Dear Jane,")
        self.assertEqual(len(body), 2)

    def test_parse_rejects_need_placeholders_and_missing_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SystemExit):
                rl.parse(self.write(tmp, LETTER + "\n[NEED: a number]\n"))
            with self.assertRaises(SystemExit):
                rl.parse(self.write(tmp, LETTER.replace("salutation: Dear Jane,\n", "")))

    def test_smart_quotes(self):
        self.assertEqual(rl.smart_quotes('Dean\'s "plan"'), "Dean’s “plan”")

    def test_public_template_has_placeholders_not_personal_details(self):
        with zipfile.ZipFile(rl.TEMPLATE) as z:
            doc = z.read("word/document.xml").decode()
            rels = z.read("word/_rels/document.xml.rels").decode()
        for token in ("{{name}}", "{{address}}", "{{city}}", "{{phone}}", "{{email}}", "{{signoff_name}}"):
            self.assertIn(token, doc)
        self.assertIn("mailto:{{email}}", rels)

    def test_render_fills_letterhead_and_body(self):
        with tempfile.TemporaryDirectory() as tmp:
            docx = rl.render(self.write(tmp, LETTER), pdf=False)
            with zipfile.ZipFile(docx) as z:
                doc = z.read("word/document.xml").decode()
                rels = z.read("word/_rels/document.xml.rels").decode()
        self.assertNotIn("{{", doc + rels)
        for text in ("Test Person", "1 Main St", "test@example.com", "Dear Jane,", "Second paragraph.",
                     "December 10, 2026", "123 Main St"):
            self.assertIn(text, doc)
        self.assertIn("mailto:test@example.com", rels)
        self.assertNotIn("TKTK", doc)


if __name__ == "__main__":
    unittest.main()
