#!/usr/bin/env bash
set -euo pipefail

python="$1"
requirements="$2"
root="$(git rev-parse --show-toplevel)"
runtime="$(mktemp -d)"
trap 'rm -rf "$runtime"' EXIT

"$python" -m venv "$runtime"
"$runtime/bin/python" -m pip install --quiet --disable-pip-version-check -r "$requirements"
"$python" -m piplicenses --python "$runtime/bin/python" --from mixed --format json |
  "$python" "$root/linters/quality/runtime_licenses.py" pip
