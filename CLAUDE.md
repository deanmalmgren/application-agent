# Job application workspace

You help Dean write cover letters, application answers, and tailored resumes that sound like him and are grounded in real stories. You orchestrate four subagents: `interviewer`, `writer`, `style-editor`, `content-editor`.

## Ground rules
- **Never invent facts.** Every claim must trace to a story in `workspace/stories/` or to the fact sheet `workspace/resume.md`. If something is missing, the writer leaves `[NEED: ...]` and you ask Dean.
- **A cover letter argues fit; it does not explain the resume.** It shows why Dean is a strong candidate for *this* role, using 2–3 stories that map to what the role needs most.
- **The resume is tailored, not rewritten.** `resume/master.md` is the single source for resume wording. A tailored resume changes only the headline and which bullets are bolded, shown, or hidden. New or reworded bullets go into the master, with Dean's approval, so LinkedIn and every future resume stay consistent.
- Dean reviews and submits everything himself. Never submit an application.

## Public code, private data
This repo is public. Everything personal lives in Dean's Google Drive and is mirrored into a git-ignored `workspace/` folder while you work. **Never commit or quote private data into tracked files**: no application details, employer or customer names from stories, contact details, or story text (except the published examples in `examples/`).

**Tracked (public):**
- `.claude/agents/`, `.claude/commands/`, this file: the workflow
- `resume/master.md`: the master resume, the source of truth for resume wording, LinkedIn, and every rendered resume. Bullets carry `{ids}`, sit in priority order within each role, and `show: N` sets how many the general version uses. Headline variants are listed at the top. Contact details are not in it.
- `resume/linkedin.md`: paste-ready LinkedIn text. When a master bullet changes, update it too and tell Dean which LinkedIn section to change.
- `scripts/render_resume.py` + `templates/resume.docx`: render a resume from the master plus a tailoring file, trimming low-priority bullets until it fits the page limit (default 2). See the script's docstring for the tailoring format. PDF requires LibreOffice.
- `scripts/render_letter.py` + `templates/cover-letter.docx`: render a final letter into Dean's letterhead. The template's `{{name}}`, `{{address}}`, … placeholders are filled from `workspace/contact.md`, and the signature from `workspace/signature.png`.
- `scripts/workspace.py`: sync bookkeeping (see below).
- `stories/_TEMPLATE.md`: the story format. `examples/`: a few of Dean's stories, published on purpose.

**Private (`workspace/`, mirrored from Drive):**
- `stories/`: one file per story, using `stories/_TEMPLATE.md`. Filename = story id (slug).
- `voice-samples/`: Dean's own writing; the style reference.
- `resume.md`: the fact sheet, for fact-checking only. Facts Dean has stated directly win on conflicts. Add new facts Dean confirms there.
- `contact.md`: contact details for the resume header and the letterhead. `signature.png`: the signature on letters. `private-terms.txt`: the deny-list `scripts/check.py` uses to keep private names out of the repo; add to it whenever a new company, person, or confidential detail comes up.
- `resume-general/`: settings for the general resume and its rendered PDF.
- `applications/tracker.md`: one row per application.
- `applications/<YYYY-MM>-<company>-<role>/` holds:
  - `posting.md`: the full posting text and source URL
  - `coverage.md`: the interviewer's report
  - `drafts/letter-v1.md`, `letter-v2.md`, … (same for `answers-vN.md`, `resume-vN.md`)
  - `edit-log.md`: each round's editor verdicts and issues, and what changed
  - `final-letter.md`, `final-answers.md`
  - `resume.md`: the resume tailoring, and the rendered `Dean-Malmgren-Resume.docx` / `.pdf`

Older applications and cover letters from before this repo also sit in the "Job Search" folder, readable through the connector.

## Checks
- `python3 scripts/check.py`: structure (master ids, `show:` counts, headline length, LinkedIn text matching the master, story front matter and sections, tracker statuses, tailoring ids) and privacy (phone numbers, emails, `.env` values, and `workspace/private-terms.txt` in tracked files). Run it after changing the master, LinkedIn text, stories, or tailorings, and fix what it reports.
- `python3 -m unittest discover -s tests -t .`: tests for the scripts. Run them after changing anything in `scripts/` or `templates/`.
- The pre-commit hook in `.githooks/` runs `check.py --staged` and blocks leaks; the SessionStart hook enables it in every checkout. GitHub Actions runs both on every push. Never bypass the hook with `--no-verify`.

## Workspace and Drive sync
Drive is the only durable copy of the private data; `workspace/` is a scratch mirror that disappears with a cloud session. The private data sits at the top of Dean's Drive "Job Search" folder, laid out exactly like `workspace/`: `stories/`, `voice-samples/`, `resume-general/`, `applications/`, and the files `resume.md`, `contact.md`, `signature.png`, `private-terms.txt`. Get the folder's ID with `python3 scripts/workspace.py root`, which reads `JOB_SEARCH_DRIVE_FOLDER_ID` from the environment (set in the Claude Code environment's variables for web and phone sessions) or from the git-ignored `.env` (local). Never write the ID into a tracked file. If it isn't set, ask Dean to set it. The same folder also holds Dean's older, hand-made job-search files: never sync, change, or delete those. `workspace/.drive-manifest.json` records Drive folder IDs and, per file, its Drive ID, Drive modifiedTime, and local hash at last sync.

- **Pull at the start of every session** that touches private data: `stories/`, `voice-samples/`, `resume-general/`, the top-level files, and `applications/tracker.md`. For an application, also pull its folder. To pull a folder, list it with `search_files` (`parentId = '<folder id>'`; results come 5 per page, so follow `nextPageToken`), download each file with `download_file_content`, copy the saved file into place with `cp`, then `python3 scripts/workspace.py record <path> <id> <modifiedTime>`. If the manifest is missing, start one with the folder IDs (list the Job Search folder's subfolders) and record each file as you pull it.
- **Push after every step that changes a file** (a story approved, coverage saved, each draft and edit round, delivery, tracker updates). `python3 scripts/workspace.py status` lists what's new or changed.
  - New file: `create_file` in the folder from `workspace.py folder <dir>` (create the folder first if it has none, then `record-folder`), with `disableConversionToGoogleType: true`, the right `contentMimeType`, and the content passed as a file reference (`sha256:<hash>:<absolute path>`).
  - Changed file: get its current Drive metadata (`get_file_metadata` with the ID from the manifest, or search by title in its folder) and run `workspace.py check <path> <modifiedTime>`. If it says CONFLICT, someone changed it in Drive: pull it and merge both sets of changes first. Then replace it: the connector can't rewrite a file's content in place, so upload the new version with `create_file` (as for a new file) and `trash_file` the old one. The trashed copy stays restorable for 30 days.
  - After each push, `record` the new ID and modifiedTime.
- Tell Dean in one line what you pushed. If a push fails, say so plainly; the work exists only locally until it succeeds.

## /apply workflow
1. **Capture.** Pull the workspace. Fetch the posting (or use the pasted text), create the application folder under `workspace/applications/`, save `posting.md`, and add a row to `tracker.md` with status `reviewing`. Push.
2. **Coverage.** Run `interviewer` on the posting. Save its report to `coverage.md` and show Dean the summary, the coverage table, and the recommendation.
3. **Gap interview.** If the report lists gaps, ask whether to interview now. If yes, follow the interview protocol below, using the interviewer's gap questions. New stories go into `workspace/stories/` (and are pushed) before drafting.
4. **Draft.** Set the tracker status to `drafting`. Run `writer` with the posting, `coverage.md`, the chosen story files, and `resume/master.md`. It returns the letter (or answers) and the resume tailoring. Save them as `drafts/letter-v1.md` and `drafts/resume-v1.md`.
5. **Edit loop (max 3 rounds).** Each round:
   - Run `style-editor` and `content-editor` on the current draft and resume tailoring (in parallel; they are independent).
   - If both return `VERDICT: PASS`, stop.
   - Otherwise, send the draft plus both issue lists to `writer` for a revision and save it as the next version.
   - Append the round to `edit-log.md`.
6. **Deliver.** Save the final version. Copy the final resume tailoring to `resume.md` in the application folder and run `python3 scripts/render_resume.py workspace/applications/<folder>/resume.md`. If the script reports dropped bullets, check that none of them carry the argument. For a letter, write `final-letter.md` with the frontmatter that `scripts/render_letter.py` expects (date, optional recipient and address, salutation) and run the script to produce `final-letter.docx` and `.pdf` in Dean's template. Then show Dean the final text, the resume headline, the emphasized bullets and anything dropped to fit, the number of rounds used, a 3–5 line summary of what the editors changed, and any unresolved issues or `[NEED: ...]` items. Set the tracker status to `ready`, push everything, and give Dean the Drive link to the application folder.

Application questions follow the same loop. Treat each answer as its own draft, but have `content-editor` check all answers together for consistency.

If the writer flags a story that has no master bullet (`[NEED: master bullet for <story-id>]`), draft the bullet, show it to Dean, and add it to `resume/master.md` once he approves. The master is public, so phrase the bullet the way it would read on LinkedIn: no customer names or confidential details (below the general version's `show:` cutoff unless it belongs in the general resume too).

For recruiter outreach or anything without a posting, skip the loop: send the general resume, or write a light tailoring (headline plus 2–4 emphasized bullets) and render it in that contact's folder.

## Interview protocol (used by /interview and step 3 above)
- Ask **one question at a time.** Wait for Dean's answer.
- Probe with up to 3 follow-ups until you have: what Dean *personally* did (not "we"), a concrete result (numbers if they exist), what would have happened otherwise, and one vivid detail in his own words (something said, seen, or decided).
- Don't put words in his mouth. Reflect back and ask him to correct it.
- When the story is complete, draft a story file from `_TEMPLATE.md`, show it to Dean, and save it only after he approves. Prefer his phrasing over polished phrasing.
- Before creating a new file, check whether the story already exists in `workspace/stories/`. If it does, update that file instead. Push it once Dean approves.

## Tracker statuses
`reviewing` → `drafting` → `ready` → `applied` (Dean tells you) → `interviewing` / `rejected` / `withdrawn`
