#!/usr/bin/env python3
"""Structure and privacy checks for the repo (and the private workspace, when it's there).

    python3 scripts/check.py            check everything
    python3 scripts/check.py --staged   privacy-check only the files staged for commit (used by the pre-commit hook),
                                        plus the structure checks

Structure:
- resume/master.md: unique ids, `show:` counts that fit, headlines of 97 characters or fewer
- resume/linkedin.md: every bullet still matches a bullet in the master
- stories (examples/stories, and workspace/stories if present): required front matter and sections; id = filename
- workspace/applications (if present): tracker statuses, tracker folders exist, tailoring ids exist in the master

Privacy (this repo is public):
- no tracked file under workspace/
- no phone numbers (except fictional 555 numbers) or email addresses in tracked text files
- none of the terms in workspace/private-terms.txt (one per line, case-insensitive), and none of the values in .env.
  Both stay out of git; without them (e.g. on GitHub Actions) only the generic checks run.

Exits 1 if anything fails. Standard library only.
"""

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from render_resume import MASTER, WORKSPACE, parse_master, parse_tailoring  # noqa: E402

HEADLINE_MAX = 97
STATUSES = {"reviewing", "drafting", "ready", "applied", "interviewing", "rejected", "withdrawn"}
STORY_KEYS = ["id", "title", "when", "org", "role", "tags", "confidential"]
STORY_SECTIONS = ["## Situation", "## Result", "## The detail", "## Best used for"]
STORY_ACTION_SECTIONS = ["## What I did", "## What happened"]  # one of these (prefix match)

PHONE_RE = re.compile(r"(?<![\w.])\+?1?[ .(-]*\d{3}[ .)-]+\d{3}[ .-]\d{4}(?![\w.])")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
ALLOWED_EMAILS = re.compile(r"(@anthropic\.com|@users\.noreply\.github\.com|@example\.(com|org))$", re.I)

errors = []


def fail(where, msg):
    errors.append(f"{where}: {msg}")


# ---------- structure ----------

def all_master_bullets(master):
    return [b for s in master["sections"] for e in s["entries"] for b in e["bullets"]]


def check_master():
    master = parse_master(MASTER)
    ids = list(master["headlines"]) + [b["id"] for b in all_master_bullets(master)]
    for dup in sorted({i for i in ids if ids.count(i) > 1}):
        fail("resume/master.md", f"duplicate id {{{dup}}}")
    for hid, text in master["headlines"].items():
        if len(text) > HEADLINE_MAX:
            fail("resume/master.md", f"headline {{{hid}}} is {len(text)} characters (max {HEADLINE_MAX})")
    for s in master["sections"]:
        for e in s["entries"]:
            name = e["org"] or s["title"]
            if not e["bullets"]:
                fail("resume/master.md", f"{name}: no bullets")
            if e["show"] is not None and not 1 <= e["show"] <= len(e["bullets"]):
                fail("resume/master.md", f"{name}: show: {e['show']} but {len(e['bullets'])} bullets")
    return master


def check_linkedin(master):
    path = ROOT / "resume" / "linkedin.md"
    strip = lambda t: re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t).strip()
    known = {strip(b["text"]) for b in all_master_bullets(master)}
    for n, line in enumerate(path.read_text().splitlines(), 1):
        if line.startswith("- ") and line[2:].strip() not in known:
            fail(f"resume/linkedin.md:{n}", "bullet doesn't match any bullet in resume/master.md "
                 "(update one to match the other)")


def check_story(path):
    text = path.read_text()
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return fail(path, "missing front matter")
    keys = dict(line.split(":", 1) for line in m.group(1).splitlines() if ":" in line)
    keys = {k.strip(): v.strip() for k, v in keys.items()}
    for k in STORY_KEYS:
        if not keys.get(k):
            fail(path, f"front matter is missing '{k}'")
    if keys.get("id") and keys["id"] != path.stem:
        fail(path, f"id '{keys['id']}' doesn't match the filename")
    for sec in STORY_SECTIONS:
        if f"\n{sec}\n" not in text:
            fail(path, f"missing section '{sec}'")
    if not any(f"\n{sec}" in text for sec in STORY_ACTION_SECTIONS):
        fail(path, "missing a '## What I did' (or '## What happened') section")


def check_stories():
    dirs = [ROOT / "examples" / "stories", WORKSPACE / "stories"]
    for d in dirs:
        for p in sorted(d.glob("*.md")) if d.exists() else []:
            if p.name != "_TEMPLATE.md":
                check_story(p)


def check_applications(master):
    apps = WORKSPACE / "applications"
    if not apps.exists():
        return
    tracker = apps / "tracker.md"
    if tracker.exists():
        for n, line in enumerate(tracker.read_text().splitlines(), 1):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 5 or not re.match(r"\d{4}-\d{2}-\d{2}$", cells[0]):
                continue  # header, separator, or prose
            if cells[3] not in STATUSES:
                fail(f"tracker.md:{n}", f"unknown status '{cells[3]}'")
            link = re.search(r"\]\(([^)]+)\)", cells[4])
            if link and not (apps / link.group(1)).is_dir():
                fail(f"tracker.md:{n}", f"folder {link.group(1)} not in workspace/applications")
    known = {b["id"] for b in all_master_bullets(master)}
    for t in sorted(list(apps.glob("*/resume.md")) + list(WORKSPACE.glob("resume-general/resume.md"))):
        try:
            tailoring = parse_tailoring(t)
        except SystemExit as e:
            fail(t.relative_to(WORKSPACE), str(e))
            continue
        for bid in tailoring["emphasize"] + tailoring["include"] + tailoring["exclude"]:
            if bid not in known:
                fail(t.relative_to(WORKSPACE), f"unknown bullet id '{bid}'")
        h = tailoring["headline"]
        if h not in master["headlines"] and len(h) > HEADLINE_MAX:
            fail(t.relative_to(WORKSPACE), f"custom headline is {len(h)} characters (max {HEADLINE_MAX})")


# ---------- privacy ----------

def tracked_files(staged):
    cmd = ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"] if staged else ["git", "ls-files"]
    out = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return [p for p in out.splitlines() if p]


def private_terms():
    path = WORKSPACE / "private-terms.txt"
    terms = []
    if path.exists():
        terms = [t.strip() for t in path.read_text().splitlines() if t.strip() and not t.startswith("#")]
    env = ROOT / ".env"  # every value in .env is a secret by definition (e.g. the Drive folder ID)
    if env.exists():
        terms += [v.strip().strip('"\'') for k, _, v in (l.partition("=") for l in env.read_text().splitlines())
                  if k.strip() and not k.startswith("#") and v.strip()]
    return terms


def check_privacy(staged):
    terms = private_terms()
    term_res = [(t, re.compile(r"(?<!\w)" + re.escape(t) + r"(?!\w)", re.I)) for t in terms]
    for rel in tracked_files(staged):
        if rel.startswith("workspace/"):
            fail(rel, "files under workspace/ must never be committed")
            continue
        path = ROOT / rel
        if not path.is_file():
            continue
        try:
            text = path.read_text()
        except UnicodeDecodeError:
            continue  # binary (e.g. the .docx template)
        for n, line in enumerate(text.splitlines(), 1):
            for phone in PHONE_RE.findall(line):
                if not re.search(r"\b555\b", phone):  # 555 numbers are reserved for fiction (test fixtures)
                    fail(f"{rel}:{n}", "looks like a phone number")
            for email in EMAIL_RE.findall(line):
                if not ALLOWED_EMAILS.search(email):
                    fail(f"{rel}:{n}", f"email address '{email}'")
            for term, rx in term_res:
                if rx.search(line):
                    fail(f"{rel}:{n}", "contains a private term from workspace/private-terms.txt or .env")
    return len(terms)


def main(argv):
    staged = "--staged" in argv
    master = check_master()
    check_linkedin(master)
    check_stories()
    check_applications(master)
    n_terms = check_privacy(staged)
    scope = "staged files" if staged else "tracked files"
    note = f"{n_terms} private terms" if n_terms else "no private-terms.txt, generic privacy checks only"
    if errors:
        print("\n".join(errors))
        print(f"\n{len(errors)} problem(s). ({scope}; {note})")
        return 1
    print(f"ok ({scope}; {note})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
