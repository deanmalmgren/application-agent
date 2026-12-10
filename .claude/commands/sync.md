Sync the local workspace with Dean's private Google Drive folder, following "Workspace and Drive sync" in CLAUDE.md.

$ARGUMENTS

- No argument or `pull`: pull the shared data (stories, voice samples, resume-general, and the files at the top: `resume.md`, `contact.md`, `signature.png`, `private-terms.txt`) and `applications/tracker.md`.
- `pull <application folder>`: also pull that application's folder.
- `push`: run `python3 scripts/workspace.py status` and push every new or changed file, with the check-before-push rule.
- `status`: show what's out of sync without changing anything.

Report what moved in one or two lines, and any conflicts.
