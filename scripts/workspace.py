#!/usr/bin/env python3
"""Bookkeeping for the local workspace/ mirror of the private Google Drive folder.

Claude moves the files with the Google Drive connector. This script only tracks state, so it knows what to push
and can catch a conflicting edit made in Drive since we last synced.

    python3 scripts/workspace.py root
        The Drive folder ID that holds the private data, from $JOB_SEARCH_DRIVE_FOLDER_ID or .env.

    python3 scripts/workspace.py status
        Files that are new or changed locally since they were last pulled or pushed (these need a push),
        and files the manifest knows about that are missing locally (these need a pull).

    python3 scripts/workspace.py folder <path>
        The Drive folder ID for a workspace folder such as stories or applications/<name>, if known.

    python3 scripts/workspace.py record <path> <drive-file-id> <drive-modifiedTime>
        After pulling or pushing a file, record its Drive ID, Drive modifiedTime, and current local hash.

    python3 scripts/workspace.py record-folder <path> <drive-folder-id>
        After creating a Drive folder, remember its ID.

    python3 scripts/workspace.py check <path> <drive-modifiedTime>
        Before overwriting a file in Drive: exits 1 (CONFLICT) if Drive's copy changed since we last synced it.

The manifest lives at workspace/.drive-manifest.json and is never committed.
"""

import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKSPACE = Path(os.environ.get("APPLICATION_WORKSPACE", ROOT / "workspace"))
MANIFEST = WORKSPACE / ".drive-manifest.json"
ROOT_ENV = "JOB_SEARCH_DRIVE_FOLDER_ID"


def drive_root():
    """The private Drive folder ID: from the environment (Claude Code on the web) or .env (local). Never committed."""
    value = os.environ.get(ROOT_ENV)
    env_file = ROOT / ".env"
    if not value and env_file.exists():
        for line in env_file.read_text().splitlines():
            key, _, val = line.partition("=")
            if key.strip() == ROOT_ENV:
                value = val.strip().strip('"\'')
    if not value:
        sys.exit(f"{ROOT_ENV} is not set. Put it in .env (see .env.example) or in the Claude Code environment's "
                 "variables, then try again.")
    return value


def load():
    if not MANIFEST.exists():
        sys.exit(f"no manifest at {MANIFEST}; pull the workspace from Drive first (see CLAUDE.md)")
    return json.loads(MANIFEST.read_text())


def save(m):
    MANIFEST.write_text(json.dumps(m, indent=1, sort_keys=True) + "\n")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def local_files():
    return sorted(p.relative_to(WORKSPACE).as_posix() for p in WORKSPACE.rglob("*")
                  if p.is_file() and not any(part.startswith(".") for part in p.relative_to(WORKSPACE).parts))


def status(m):
    files = m["files"]
    new = [p for p in local_files() if p not in files]
    changed = [p for p in local_files() if p in files and sha(WORKSPACE / p) != files[p]["sha256"]]
    missing = [p for p in files if not (WORKSPACE / p).exists()]
    for label, paths in (("new (push)", new), ("changed (push)", changed), ("missing locally (pull)", missing)):
        for p in paths:
            parent = os.path.dirname(p)
            folder = m["folders"].get(parent, "?  (create the Drive folder first)")
            print(f"{label:24} {p}    folder={folder}")
    if not (new or changed or missing):
        print("in sync")


def main(argv):
    if not argv:
        sys.exit(__doc__)
    cmd, args = argv[0], argv[1:]
    if cmd == "root":
        print(drive_root())
        return
    m = load()
    if cmd == "status":
        status(m)
    elif cmd == "folder":
        print(m["folders"].get(args[0].strip("/"), ""))
    elif cmd == "record":
        path, file_id, modified = args
        m["files"][path] = {"id": file_id, "modifiedTime": modified, "sha256": sha(WORKSPACE / path)}
        save(m)
    elif cmd == "record-folder":
        path, folder_id = args
        m["folders"][path.strip("/")] = folder_id
        save(m)
    elif cmd == "check":
        path, drive_modified = args
        known = m["files"].get(path, {}).get("modifiedTime")
        if known and drive_modified > known:
            print(f"CONFLICT: {path} changed in Drive at {drive_modified}, after our last sync at {known}. "
                  "Pull it, merge, then push.")
            sys.exit(1)
        print("ok")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
