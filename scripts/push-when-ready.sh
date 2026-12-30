#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
REMOTE="${REMOTE:-https://github.com/nguyenthiyen2692-bit/yoga-yensac-clips.git}"
if ! git rev-parse --git-dir >/dev/null 2>&1; then
  git init -b main
fi
git remote remove origin 2>/dev/null || true
git remote add origin "$REMOTE"
git add -A
git diff --cached --quiet && echo "Nothing to commit" || git commit -m "chore: phase-1 import from yoga-mantra@21bfda4"
git push -u origin main