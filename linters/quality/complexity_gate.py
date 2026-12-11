from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from radon.complexity import add_inner_blocks, cc_visit

ROOT = Path(__file__).resolve().parents[2]
LIMIT = 20


def main() -> int:
    """Bloqueia funções novas acima do grau C e agravamento das exceções registradas."""
    settings = json.loads(
        (ROOT / "linters/quality/complexity-baseline.json").read_text()
    )
    files = subprocess.check_output(
        [
            "git",
            "ls-files",
            "-z",
            "--cached",
            "--others",
            "--exclude-standard",
            "--",
            *sys.argv[1:],
        ],
        cwd=ROOT,
    ).decode()
    failed = False
    for name in sorted(set(files.split("\0"))):
        path = ROOT / name
        if (
            path.suffix != ".py"
            or "tests" in path.relative_to(ROOT).parts
            or not path.is_file()
        ):
            continue
        for block in add_inner_blocks(cc_visit(path.read_text(encoding="utf-8"))):
            key = f"{name}:{block.fullname}"
            maximum = settings.get(key, LIMIT)
            if block.complexity > maximum:
                print(
                    f"{name}:{block.lineno}: {block.fullname} "
                    f"complexidade {block.complexity}, limite {maximum}"
                )
                failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
