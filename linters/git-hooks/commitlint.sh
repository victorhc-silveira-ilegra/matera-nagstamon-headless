#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${REPO_ROOT}"

if ! command -v npx >/dev/null 2>&1; then
  echo "[ERRO] npx ausente. Instale Node.js e npm para executar Commitlint." >&2
  exit 1
fi

case "${1:-}" in
  --stdin) args=() ;;
  *)
    if [[ $# -ne 1 || ! -f "$1" ]]; then
      echo "[ERRO] Informe o arquivo de mensagem ou use --stdin." >&2
      exit 1
    fi
    args=(--edit "$1")
    ;;
esac

exec npx --yes -p @commitlint/cli@20.5.3 -p @commitlint/config-conventional@20.5.3 \
  commitlint --config linters/commitlint.config.mjs "${args[@]}"
