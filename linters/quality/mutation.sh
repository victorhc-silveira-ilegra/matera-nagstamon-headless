#!/usr/bin/env bash
set -euo pipefail

python="$1"
project="$2"
source="$3"
stats_root="$(mktemp -d)"
trap 'rm -rf "$stats_root"' EXIT
cp -R "$project/$source" "$project/tests" "$project/pyproject.toml" "$stats_root/"
cd "$stats_root"

"$python" -m mutmut run --max-children 2
"$python" -m mutmut export-cicd-stats
"$python" - mutants/mutmut-cicd-stats.json <<'REPORT'
import json
import sys
from pathlib import Path

stats = json.loads(Path(sys.argv[1]).read_text())
total = stats["total"]
killed = stats["killed"]
print(f"Mutmut: {killed}/{total} mutantes eliminados (mínimo: 80%).")
if not total or killed * 100 < total * 80:
    raise SystemExit(1)
REPORT
