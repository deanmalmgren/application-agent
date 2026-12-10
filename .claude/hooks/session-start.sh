#!/usr/bin/env bash
# Runs at the start of every Claude Code session (see .claude/settings.json).
cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)"

# Git hooks aren't cloned, so turn on the privacy pre-commit hook in every checkout.
git config core.hooksPath .githooks 2>/dev/null || true

# Cloud sessions (Claude Code on the web and phone) run on Linux without LibreOffice, which the renderers need
# for PDFs. Install it in the background so the session isn't held up; it takes a minute or two.
if [ "$(uname)" = "Linux" ] && ! command -v soffice >/dev/null 2>&1 && command -v apt-get >/dev/null 2>&1; then
  SUDO=""; [ "$(id -u)" != "0" ] && command -v sudo >/dev/null 2>&1 && SUDO="sudo"
  nohup bash -c "$SUDO apt-get update -qq && DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y -qq --no-install-recommends libreoffice-writer" \
    >/tmp/libreoffice-install.log 2>&1 &
  echo "Installing LibreOffice in the background for PDF rendering (log: /tmp/libreoffice-install.log)."
fi

# Remind the session where the private data lives.
if [ -z "${JOB_SEARCH_DRIVE_FOLDER_ID:-}" ] && ! grep -q '^JOB_SEARCH_DRIVE_FOLDER_ID=.' .env 2>/dev/null; then
  echo "JOB_SEARCH_DRIVE_FOLDER_ID is not set: ask Dean to set it before pulling private data (see .env.example)."
fi
exit 0
