#!/usr/bin/env bash
# Commit and push the current state, keeping compiled binaries and files over 5 MB out of the repository.
cd "$(dirname "$0")"
find areas debunk independent -type f -size -5000k 2>/dev/null | while read -r f; do
  if head -c4 "$f" | grep -q "ELF"; then grep -qxF "/$f" .gitignore || echo "/$f" >> .gitignore; fi
done
find areas debunk independent -type f -size +5000k 2>/dev/null | while read -r f; do
  git check-ignore -q "$f" || echo "/$f" >> .gitignore
done
git add -A
if git diff --cached --name-only | grep -q "^data/private/"; then
  echo "REFUSED: files under data/private/ are staged. Private data is never committed."; git reset -q; exit 1
fi
git diff --cached --quiet && { echo "nothing to commit"; exit 0; }
git commit -q -m "${1:-Work in progress}

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01DwsErBtnSndfhiEdGYeqZN"
git push -q origin claude/fervent-gauss-9m171k 2>&1 | grep -v -e negotiation -e acknowledg
git log --oneline | head -1
