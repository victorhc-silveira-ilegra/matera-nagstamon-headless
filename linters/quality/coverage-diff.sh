#!/usr/bin/env bash
set -euo pipefail

python="$1"
report="$2"
tier="${3:-full}"
base="${QUALITY_GIT_BASE:-}"
if [[ -z "$base" ]]; then
  if git show-ref --verify --quiet refs/remotes/origin/main; then
    base="$(git merge-base HEAD refs/remotes/origin/main)"
  elif git rev-parse --verify --quiet HEAD^ >/dev/null; then
    base="$(git rev-parse HEAD^)"
  else
    base="$(git hash-object -w -t tree /dev/null)"
  fi
fi
if [[ "$base" == 0000000000000000000000000000000000000000 ]]; then
  base="$(git hash-object -w -t tree /dev/null)"
fi

diff_file="$(mktemp)"
trap 'rm -f "$diff_file"' EXIT
git diff --find-renames --ignore-space-change "$base" -- . > "$diff_file"
scope=()
if [[ "$tier" == operations ]]; then
  scope=(--include 'scripts/operations/*.py' --exclude 'scripts/operations/gates/*' 'scripts/operations/clean_workspace.py')
fi
if [[ "$report" == *.xml && "$tier" != operations ]]; then
  scope+=(--branch-coverage)
fi
"$python" -m diff_cover.diff_cover_tool "$report" --diff-file "$diff_file"   --fail-under 100 --total-percent-float --show-uncovered "${scope[@]}"
