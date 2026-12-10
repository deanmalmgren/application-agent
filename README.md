# application-agent

[![checks](https://github.com/deanmalmgren/application-agent/actions/workflows/checks.yml/badge.svg)](https://github.com/deanmalmgren/application-agent/actions/workflows/checks.yml)

A small team of Claude Code agents that helps me write cover letters, application answers, and tailored resumes that sound like me and are grounded in things I actually did.

I built it for my own job search. It's public to show, rather than tell, how I work with agentic systems. My stories, applications, and contact details live in a private Google Drive folder, not in this repo.

## How it works

`/apply <posting>` runs one application end to end:

1. **Capture**: save the posting and add it to the tracker.
2. **Coverage**: the `interviewer` agent reads the posting like an executive recruiter, ranks the 5–7 things the role really needs, maps each to my best stories, and rates coverage strictly.
3. **Gap interview**: for anything the stories don't cover, Claude interviews me one question at a time and saves a new story only after I approve it.
4. **Draft**: the `writer` agent drafts the letter (or answers) from the lead stories, plus a resume tailoring: a headline and the bullets to emphasize, chosen to make the same argument as the letter.
5. **Edit loop** (up to 3 rounds): two independent editors review every draft in parallel. `style-editor` checks voice against my published writing and hunts AI-sounding prose. `content-editor` fact-checks every claim against the story bank and asks whether the letter could be sent to a different company with only the name swapped.
6. **Deliver**: render the letter into my letterhead and the resume into an ATS-safe template, as Word and PDF, and push it all to Drive.

The rules that make it trustworthy:
- **No invented facts.** Every claim traces to a story file or a fact sheet. Missing facts become `[NEED: ...]` and the agent asks me.
- **A letter argues fit; it doesn't recap the resume.**
- **The resume is tailored, not rewritten.** [`resume/master.md`](resume/master.md) holds every bullet once, in priority order. A tailoring only picks the headline and which bullets to bold; [`scripts/render_resume.py`](scripts/render_resume.py) then trims the lowest-priority bullets until it fits on two pages.
- **I review and submit everything myself.**

## Layout

| Path | What |
|---|---|
| [`CLAUDE.md`](CLAUDE.md) | The orchestrator's instructions: workflow, interview protocol, sync rules |
| [`.claude/agents/`](.claude/agents/) | `interviewer`, `writer`, `style-editor`, `content-editor` |
| [`.claude/commands/`](.claude/commands/) | `/apply`, `/interview`, `/sync` |
| [`resume/`](resume/) | The master resume and paste-ready LinkedIn text |
| [`scripts/`](scripts/) | Resume and letter renderers (Word → PDF via LibreOffice), Drive sync bookkeeping |
| [`stories/_TEMPLATE.md`](stories/_TEMPLATE.md), [`examples/`](examples/) | The story format, and three real stories |
| [`tests/`](tests/), [`scripts/check.py`](scripts/check.py) | Unit tests, plus structure and privacy checks run by a pre-commit hook and GitHub Actions |

## Public code, private data

Everything personal lives in a Google Drive folder (its ID comes from an environment variable, never the repo) and is mirrored into a git-ignored `workspace/` folder during a session. Claude pulls at the start, pushes after every step, and checks Drive's modified time before overwriting anything, so an edit made elsewhere isn't silently lost. The Google Drive connector works the same from my laptop, the web, and my phone. A pre-commit hook blocks phone numbers, email addresses, and a private deny-list of names from ever reaching this repo.

## Using it yourself

1. Fork it and replace `resume/master.md` with your own.
2. Make a Drive folder with `stories/`, `voice-samples/`, `applications/`, a fact sheet (`resume.md`), `contact.md` (see the placeholders in `templates/cover-letter.docx`), and `signature.png`. Connect Google Drive in Claude, and put the folder's ID in `.env` (see `.env.example`) or your Claude Code environment's variables.
3. Run `/interview` a few times to seed your story bank, then `/apply` with a job posting.
