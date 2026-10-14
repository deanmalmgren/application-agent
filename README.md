# application-agent

Cover letters and application answers built from a reusable story bank, with a writer and two independent editors.

## Setup
1. Create a **private** GitHub repo and push this folder to it.
2. Add your resume to `resume.md` (used only for fact-checking, never as an outline).
3. Drop 3–5 things you've written and like into `voice-samples/` (emails, posts, an old letter).
4. Open the repo in Claude Code and run `/interview` a few times to seed `stories/`.

## Daily use
- `/apply <job URL or pasted posting>`: coverage check, then the gap interview if needed, then a draft and the edit loop
- `/interview`: general story intake, no posting needed
- `/interview <theme>`: targeted intake, e.g. `/interview managing a failing project`

If a posting URL is behind a login (LinkedIn often is), paste the posting text instead.
