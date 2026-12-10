#!/usr/bin/env python3
"""Render a resume from resume/master.md into templates/resume.docx, and to PDF if LibreOffice is installed.

Usage: python3 scripts/render_resume.py <tailoring file>

    python3 scripts/render_resume.py workspace/resume-general/resume.md
    python3 scripts/render_resume.py workspace/applications/<folder>/resume.md

The tailoring file is frontmatter only:

    ---
    headline: civic                            # a headline id from master.md, or literal headline text
    emphasize: pfwd-agentic, pfwd-soc2         # bullet ids to bold and move to the top of their role
    include: pfwd-identity                     # optional: extra bullet ids to show (not bolded)
    exclude: add-early                         # optional: bullet ids to leave out
    pages: 2                                   # optional: page limit (default 2)
    ---

The general version shows each role's top `show: N` bullets (see master.md), plus whatever the tailoring file
adds. If the PDF runs over the page limit, bullets that are neither emphasized nor included are dropped,
one at a time from the bottom of the resume up (cycling through roles), until it fits.

Outputs Dean-Malmgren-Resume.docx (and .pdf) next to the tailoring file. Standard library only.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
MASTER = ROOT / "resume" / "master.md"
TEMPLATE = ROOT / "templates" / "resume.docx"
WORKSPACE = Path(os.environ.get("APPLICATION_WORKSPACE", ROOT / "workspace"))
CONTACT = WORKSPACE / "contact.md"  # private: pronouns, location, phone, email, links
OUTPUT_NAME = "Dean-Malmgren-Resume"
HYPERLINK = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink"

BULLET_RE = re.compile(r"^- \{([\w-]+)\}\s+(.*)$")
SHOW_RE = re.compile(r"<!--\s*show:\s*(\d+)\s*-->")
LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


# ---------- parsing ----------

def parse_master(path):
    text = re.sub(r"<!--(?!\s*show:).*?-->", "", path.read_text(), flags=re.S)  # drop notes, keep show: N
    master = {"contact": {}, "headlines": {}, "sections": []}
    section = entry = None
    for line in text.splitlines():
        line = line.rstrip()
        if line.startswith("# "):
            master["name"] = line[2:].strip()
        elif line.startswith("## "):
            title = line[3:].strip()
            section = None if title == "Headlines" else {"title": title, "entries": []}
            entry = None
            if section:
                master["sections"].append(section)
            mode = "headlines" if title == "Headlines" else "section"
        elif line.startswith("### "):
            org, title, dates = ([p.strip() for p in line[4:].split("|")] + ["", ""])[:3]
            entry = {"org": org, "title": title, "dates": dates, "show": None, "bullets": []}
            section["entries"].append(entry)
        elif m := SHOW_RE.search(line):
            if entry is None:  # a section-level list (e.g. Additional) gets an untitled entry
                entry = {"org": "", "title": "", "dates": "", "show": None, "bullets": []}
                section["entries"].append(entry)
            entry["show"] = int(m.group(1))
        elif m := BULLET_RE.match(line):
            bid, body = m.groups()
            if not master["sections"] or mode == "headlines":
                master["headlines"][bid] = body
            else:
                if entry is None:
                    entry = {"org": "", "title": "", "dates": "", "show": None, "bullets": []}
                    section["entries"].append(entry)
                entry["bullets"].append({"id": bid, "text": body})
        elif re.match(r"^[a-z]+:\s", line) and "sections" in master and not master["sections"]:
            key, value = line.split(":", 1)
            master["contact"][key.strip()] = value.strip()
    return master


def load_contact(master):
    """Overlay private contact details (key: value lines) from the workspace onto anything in the master."""
    if not CONTACT.exists():
        print(f"warning: {CONTACT} not found; the resume header will have no contact details")
        return
    for line in CONTACT.read_text().splitlines():
        m = re.match(r"^([a-z]+):\s*(.+)$", line.strip())
        if m:
            master["contact"][m.group(1)] = m.group(2).strip()


def parse_tailoring(path):
    m = re.match(r"---\n(.*?)\n---", path.read_text(), re.S)
    if not m:
        sys.exit(f"{path}: needs frontmatter (see the docstring in {__file__})")
    meta = {}
    for line in m.group(1).splitlines():
        line = re.sub(r"\s+#.*$", "", line)
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip()
    as_list = lambda v: [x.strip() for x in v.strip("[]").split(",") if x.strip()]
    return {
        "headline": meta.get("headline", "default"),
        "emphasize": as_list(meta.get("emphasize", "")),
        "include": as_list(meta.get("include", "")),
        "exclude": as_list(meta.get("exclude", "")),
        "pages": int(meta.get("pages", 2)),
    }


# ---------- selection ----------

def select(master, t):
    """Return the master's sections with each entry's bullets chosen and ordered for this version."""
    known = {b["id"] for s in master["sections"] for e in s["entries"] for b in e["bullets"]}
    unknown = [b for b in t["emphasize"] + t["include"] + t["exclude"] if b not in known]
    if unknown:
        sys.exit(f"unknown bullet ids: {', '.join(unknown)}")
    chosen = []
    for s in master["sections"]:
        entries = []
        for e in s["entries"]:
            show = e["show"] if e["show"] is not None else len(e["bullets"])
            picked = [dict(b, emphasize=b["id"] in t["emphasize"],
                           keep=b["id"] in t["emphasize"] or b["id"] in t["include"])
                      for i, b in enumerate(e["bullets"])
                      if b["id"] not in t["exclude"]
                      and (i < show or b["id"] in t["emphasize"] or b["id"] in t["include"])]
            picked.sort(key=lambda b: not b["emphasize"])  # stable: emphasized first, otherwise master order
            entries.append(dict(e, bullets=picked))
        chosen.append(dict(s, entries=entries))
    return chosen


def trim_one(sections):
    """Drop one droppable bullet, cycling from the bottom of the resume up. Return False if none left."""
    candidates = [e for s in reversed(sections) for e in reversed(s["entries"])
                  if sum(not b["keep"] for b in e["bullets"]) and len(e["bullets"]) > 1]
    if not candidates:
        return False
    # Round-robin: the entry that has lost the fewest bullets so far, ties going to the lowest on the page.
    entry = min(candidates, key=lambda e: e.get("dropped", 0))
    entry["dropped"] = entry.get("dropped", 0) + 1
    for i in range(len(entry["bullets"]) - 1, -1, -1):
        if not entry["bullets"][i]["keep"]:
            del entry["bullets"][i]
            return True
    return False


# ---------- docx ----------

def smart_quotes(s):
    s = re.sub(r"(\w)'", "\\1’", s)
    s = re.sub(r"'(\w)", "‘\\1", s)
    s = re.sub(r'"(\S)', "“\\1", s)
    return s.replace('"', "”")


class Doc:
    def __init__(self):
        self.links = {}

    def link_id(self, url):
        return self.links.setdefault(url, f"rIdLink{len(self.links) + 1}")

    def runs(self, text, bold=False):
        """Text with [label](url) links, as runs and hyperlinks."""
        rpr = "<w:b/>" if bold else ""
        out, pos = [], 0
        for m in LINK_RE.finditer(text):
            out.append(self.run(text[pos:m.start()], rpr))
            out.append(f'<w:hyperlink r:id="{self.link_id(m.group(2))}">'
                       f'{self.run(m.group(1), rpr + "<w:rStyle w:val=\"ResumeLink\"/>")}</w:hyperlink>')
            pos = m.end()
        out.append(self.run(text[pos:], rpr))
        return "".join(out)

    @staticmethod
    def run(text, rpr=""):
        if not text:
            return ""
        rpr = f"<w:rPr>{rpr}</w:rPr>" if rpr else ""
        return f'<w:r>{rpr}<w:t xml:space="preserve">{escape(smart_quotes(text))}</w:t></w:r>'

    @staticmethod
    def para(style, inner):
        return f'<w:p><w:pPr><w:pStyle w:val="{style}"/></w:pPr>{inner}</w:p>'


def build_body(doc, master, headline, sections):
    c = master["contact"]
    contact = [c.get("pronouns"), c.get("location"), c.get("phone"),
               f"[{c['email']}](mailto:{c['email']})" if c.get("email") else None,
               f"[LinkedIn]({c['linkedin']})" if c.get("linkedin") else None,
               f"[GitHub]({c['github']})" if c.get("github") else None]
    parts = [
        doc.para("ResumeName", doc.run(master["name"])),
        doc.para("ResumeHeadline", doc.run(headline)),
        doc.para("ResumeContact", doc.runs(" · ".join(x for x in contact if x))),
    ]
    for s in sections:
        parts.append(doc.para("ResumeSection", doc.run(s["title"])))
        for e in s["entries"]:
            if e["org"]:
                role = doc.run(e["org"], '<w:rStyle w:val="ResumeOrg"/>')
                if e["title"]:
                    role += doc.run(f", {e['title']}")
                if e["dates"]:
                    role += '<w:r><w:tab/></w:r>' + doc.run(e["dates"], '<w:rStyle w:val="ResumeDates"/>')
                parts.append(doc.para("ResumeRole", role))
            for b in e["bullets"]:
                parts.append(doc.para("ResumeBullet", doc.runs(b["text"], bold=b["emphasize"])))
    return "".join(parts)


def write_docx(path, master, headline, sections):
    with zipfile.ZipFile(TEMPLATE) as z:
        parts = {n: z.read(n) for n in z.namelist()}
    doc = Doc()
    body = build_body(doc, master, headline, sections)
    xml = parts["word/document.xml"].decode()
    start = xml.index("<w:body>") + len("<w:body>")
    end = xml.index("<w:sectPr")
    parts["word/document.xml"] = (xml[:start] + body + xml[end:]).encode()
    rels = parts["word/_rels/document.xml.rels"].decode()
    rels = re.sub(rf'<Relationship [^>]*Type="{HYPERLINK}"[^>]*/>', "", rels)
    new = "".join(f'<Relationship Id="{rid}" Type="{HYPERLINK}" Target="{escape(url)}" TargetMode="External"/>'
                  for url, rid in doc.links.items())
    parts["word/_rels/document.xml.rels"] = rels.replace("</Relationships>", new + "</Relationships>").encode()
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in parts.items():
            z.writestr(name, data)


def soffice():
    exe = shutil.which("soffice") or "/Applications/LibreOffice.app/Contents/MacOS/soffice"
    return exe if Path(exe).exists() else None


def to_pdf(docx, outdir):
    subprocess.run([soffice(), "--headless", "--convert-to", "pdf", "--outdir", str(outdir), str(docx)],
                   check=True, capture_output=True)
    return Path(outdir) / (docx.stem + ".pdf")


def page_count(pdf):
    data = pdf.read_bytes()
    m = re.findall(rb"/Type\s*/Pages\b.*?/Count\s+(\d+)", data, re.S)
    return max(int(x) for x in m) if m else len(re.findall(rb"/Type\s*/Page\b", data))


# ---------- main ----------

def render(tailoring_path):
    master = parse_master(MASTER)
    load_contact(master)
    t = parse_tailoring(tailoring_path)
    headline = master["headlines"].get(t["headline"], t["headline"])
    sections = select(master, t)
    if "[NEED:" in MASTER.read_text() and any("[NEED:" in b["text"] for s in sections
                                               for e in s["entries"] for b in e["bullets"]):
        sys.exit("a selected bullet still contains [NEED: ...]")

    out = tailoring_path.parent / f"{OUTPUT_NAME}.docx"
    if not soffice():
        write_docx(out, master, headline, sections)
        print(f"wrote {out}\nLibreOffice not found; skipped PDF and the page-fit check (brew install --cask libreoffice)")
        return

    dropped = []
    with tempfile.TemporaryDirectory() as tmp:
        while True:
            write_docx(out, master, headline, sections)
            pdf = to_pdf(out, tmp)
            pages = page_count(pdf)
            if pages <= t["pages"]:
                break
            before = {b["id"] for s in sections for e in s["entries"] for b in e["bullets"]}
            if not trim_one(sections):
                print(f"warning: still {pages} pages with nothing left to drop")
                break
            after = {b["id"] for s in sections for e in s["entries"] for b in e["bullets"]}
            dropped += sorted(before - after)
        shutil.copy(pdf, out.with_suffix(".pdf"))

    print(f"wrote {out}\nwrote {out.with_suffix('.pdf')} ({pages} pages)")
    print(f"headline: {headline}")
    if t["emphasize"]:
        print(f"emphasized: {', '.join(t['emphasize'])}")
    if dropped:
        print(f"dropped to fit: {', '.join(dropped)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    render(Path(sys.argv[1]))
