#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${REPO_ROOT}"

git rev-parse --is-inside-work-tree >/dev/null
PYTHON_BIN="$(bash linters/git-hooks/bin/resolve_venv_python.sh)"
if ! "${PYTHON_BIN}" -m pre_commit --version >/dev/null 2>&1; then
  echo "[ERRO] pre-commit ausente. Execute make app-install antes de instalar os hooks." >&2
  exit 1
fi
if [[ "$(git config --get core.hooksPath || true)" == ".githooks" ]]; then
  git config --local --unset core.hooksPath
fi
"${PYTHON_BIN}" -m pre_commit install --config .pre-commit-config.yaml
echo "[OK] Hooks pre-commit, commit-msg e pre-push instalados."
