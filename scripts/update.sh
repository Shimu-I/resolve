#!/usr/bin/env bash
# Usage: scripts/update.sh 0005   (applies the patch, tests it, pushes under your git identity)
set -euo pipefail
cd "$(dirname "$0")/.."
[ -n "${1:-}" ] || { echo "Usage: scripts/update.sh <patch number, e.g. 0005>"; exit 1; }
[ -n "${VIRTUAL_ENV:-}" ] || { echo "Activate the venv first: source ~/.venvs/resolve/bin/activate"; exit 1; }
[ -z "$(git status --porcelain --untracked-files=no)" ] || { echo "Commit or stash your changes first."; exit 1; }
patch=$(ls -1 "$1"-*.patch ~/Downloads/"$1"-*.patch 2>/dev/null | head -1 || true)
[ -n "$patch" ] || { echo "No patch starting with $1 in this folder or ~/Downloads."; exit 1; }
git am "$patch" || { git am --abort; echo "Patch did not apply. Nothing changed."; exit 1; }
git commit --amend --no-edit --reset-author -q
if ! python -m pytest -q || ! python eval/run_eval.py; then
  echo "Tests or quality gate failed. Nothing was pushed. Undo with: git reset --hard HEAD~1"
  exit 1
fi
if [ -d web/node_modules ]; then (cd web && npm install --no-audit --no-fund --silent && npm test) || { echo "Web tests failed. Nothing was pushed."; exit 1; }; fi
rm -f "$patch"
[ -n "${SKIP_PUSH:-}" ] || env -u GIT_ASKPASS git push
echo "Done: update $1 applied and pushed."
