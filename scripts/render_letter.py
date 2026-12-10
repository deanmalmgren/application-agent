#!/usr/bin/env python3
"""Render a final cover letter (markdown) into Dean's .docx template, and to PDF if LibreOffice is installed.

Usage: python3 scripts/render_letter.py workspace/applications/<folder>/final-letter.md

The input file has simple frontmatter followed by body paragraphs separated by blank lines:

    ---
    date: October 13, 2026
    recipient: Jane Doe                                   (optional)
    address: CTO, Acme | 123 Main St | Chicago, IL 60601  (optional, "|" separates lines)
    salutation: Dear Jane Doe,
    signoff: Thank you for your consideration.            (optional, this is the default)
    ---
    First paragraph...

    Second paragraph...

Outputs <same name>.docx (and .pdf) next to the input file. Standard library only.
"""

import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "templates" / "cover-letter.docx"
# The letterhead's {{name}}, {{address}}, ... placeholders and the signature image come from the private workspace.
WORKSPACE = Path(os.environ.get("APPLICATION_WORKSPACE", ROOT / "workspace"))
CONTACT = WORKSPACE / "contact.md"
SIGNATURE = WORKSPACE / "signature.png"
SIGNATURE_PART = "word/media/image2.png"
TOKEN_RE = re.compile(r"\{\{(\w+)\}\}")
PARA_RE = re.compile(r"<w:p[ >].*?</w:p>", re.S)

# Indexes of the template's paragraphs (see templates/README.md).
DATE, RECIPIENT, ADDRESS_FIRST, ADDRESS_LAST = 10, 11, 12, 14
SALUTATION, BODY_FIRST, BODY_LAST, SIGNOFF = 17, 18, 22, 23


def parse(path):
    text = path.read_text()
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        sys.exit(f"{path}: missing frontmatter (see the docstring in {__file__})")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip()
    # Collapse ordinary whitespace only, so non-breaking spaces (U+00A0) survive.
    body = [re.sub(r"[ \t\r\n]+", " ", p).strip() for p in re.split(r"\n\s*\n", m.group(2).strip()) if p.strip()]
    for key in ("date", "salutation"):
        if not meta.get(key):
            sys.exit(f"{path}: frontmatter needs '{key}'")
    if not body:
        sys.exit(f"{path}: no body paragraphs")
    if "[NEED:" in text:
        sys.exit(f"{path}: still contains [NEED: ...] placeholders")
    return meta, body


def smart_quotes(s):
    s = re.sub(r"(\w)'", "\\1’", s)
    s = re.sub(r"'(\w)", "‘\\1", s)
    s = re.sub(r'"(\S)', "“\\1", s)
    return s.replace('"', "”")


def fill(paragraph, text):
    """Replace a paragraph's runs with one run holding `text`, keeping the first run's formatting minus the magenta placeholder color."""
    paragraph = re.sub(r'<w:color w:val="ff00ff"/>', "", paragraph)
    paragraph = re.sub(r"<w:bookmark(Start|End)[^>]*/>", "", paragraph)
    first_run = re.search(r"<w:r[ >].*?</w:r>", paragraph, re.S).group(0)
    rpr = re.search(r"<w:rPr>.*?</w:rPr>", first_run, re.S)
    run = f'<w:r>{rpr.group(0) if rpr else ""}<w:t xml:space="preserve">{escape(smart_quotes(text))}</w:t></w:r>'
    head = paragraph[: paragraph.index(first_run)]
    return head + run + "</w:p>"


def load_contact():
    if not CONTACT.exists():
        sys.exit(f"{CONTACT} not found; pull the workspace from Drive first (see CLAUDE.md)")
    return {m.group(1): m.group(2).strip()
            for m in re.finditer(r"^([a-z_]+):[ \t]*(.+)$", CONTACT.read_text(), re.M)}


def fill_tokens(text, contact, escape_xml=True):
    def sub(m):
        if m.group(1) not in contact:
            sys.exit(f"{CONTACT} has no '{m.group(1)}:' line, which the letter template needs")
        value = contact[m.group(1)]
        return escape(value) if escape_xml else value
    return TOKEN_RE.sub(sub, text)


def render(src, pdf=True):
    meta, body = parse(src)
    with zipfile.ZipFile(TEMPLATE) as z:
        parts = {name: z.read(name) for name in z.namelist()}
    xml = parts["word/document.xml"].decode()
    ps = PARA_RE.findall(xml)

    # Only rewrite paragraphs DATE..SIGNOFF; they all sit in the right-hand table cell.
    new = []
    new.append(fill(ps[DATE], meta["date"]))
    if meta.get("recipient"):
        new.append(fill(ps[RECIPIENT], meta["recipient"]))
    for line in [l.strip() for l in meta.get("address", "").split("|") if l.strip()]:
        new.append(fill(ps[ADDRESS_FIRST], line))
    new.extend(ps[ADDRESS_LAST + 1 : SALUTATION])
    new.append(fill(ps[SALUTATION], meta["salutation"]))
    new.append(fill(ps[BODY_FIRST], body[0]))
    new.extend(fill(ps[BODY_FIRST + 2], p) for p in body[1:])
    new.append(fill(ps[SIGNOFF], meta.get("signoff", "Thank you for your consideration.")))

    start = xml.index(ps[DATE])
    end = xml.index(ps[SIGNOFF]) + len(ps[SIGNOFF])
    contact = load_contact()
    parts["word/document.xml"] = fill_tokens(xml[:start] + "".join(new) + xml[end:], contact).encode()
    rels = "word/_rels/document.xml.rels"
    parts[rels] = fill_tokens(parts[rels].decode(), contact).encode()
    if SIGNATURE.exists():
        parts[SIGNATURE_PART] = SIGNATURE.read_bytes()
    else:
        print(f"note: {SIGNATURE} not found; the letter has no signature image")

    docx = src.with_suffix(".docx")
    with zipfile.ZipFile(docx, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in parts.items():
            z.writestr(name, data)
    print(f"wrote {docx}")

    if not pdf:
        return docx
    soffice = shutil.which("soffice") or "/Applications/LibreOffice.app/Contents/MacOS/soffice"
    if Path(soffice).exists():
        subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(docx.parent), str(docx)],
                       check=True, capture_output=True)
        print(f"wrote {docx.with_suffix('.pdf')}")
    else:
        print("LibreOffice not found; skipped PDF (brew install --cask libreoffice)")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    render(Path(sys.argv[1]))
