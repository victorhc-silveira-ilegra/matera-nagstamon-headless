from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ("app/scripts", "linters/quality")
CONFIG = "linters/quality/coverage-operations.ini"


def _require_complete_coverage(report: Path) -> None:
    coverage = json.loads(report.read_text(encoding="utf-8"))
    totals = coverage["totals"]
    expected = {
        path.relative_to(ROOT).as_posix()
        for source in SOURCES
        for path in (ROOT / source).rglob("*.py")
    }
    expected.update(("run.py", "app/run.py"))
    if (
        set(coverage["files"]) != expected
        or not coverage["meta"]["branch_coverage"]
        or not totals["num_statements"]
        or not totals["num_branches"]
        or totals["missing_lines"]
        or totals["missing_branches"]
    ):
        raise RuntimeError(
            "Cobertura operacional deve ser 100% de linhas e desvios em todo o escopo."
        )


def _coverage(stage: str, data: Path, *args: str) -> None:
    subprocess.run(
        [
            sys.executable,
            "-m",
            "coverage",
            stage,
            f"--rcfile={CONFIG}",
            f"--data-file={data}",
            *args,
        ],
        cwd=ROOT,
        check=True,
    )


def main() -> None:
    """Bloqueia cobertura operacional incompleta antes de publicar os relatórios."""
    directory = ROOT / "coverage"
    directory.mkdir(exist_ok=True)
    final_json = directory / "operations.json"
    final_xml = directory / "operations.xml"
    final_json.unlink(missing_ok=True)
    final_xml.unlink(missing_ok=True)
    with TemporaryDirectory(dir=directory) as work:
        data = Path(work) / ".coverage"
        report = Path(work) / final_json.name
        xml = Path(work) / final_xml.name
        _coverage(
            "run",
            data,
            "-m",
            "pytest",
            "-c",
            "app/pyproject.toml",
            "-o",
            "addopts=",
            "-q",
            "app/tests/operations",
        )
        _coverage("report", data)
        _coverage("json", data, "-o", str(report))
        _require_complete_coverage(report)
        _coverage("xml", data, "-o", str(xml))
        report.replace(final_json)
        xml.replace(final_xml)


if __name__ == "__main__":
    main()
