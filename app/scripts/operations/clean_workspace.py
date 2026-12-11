from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

_SCRIPTS_ROOT = Path(__file__).resolve().parents[1]
_APP_ROOT = Path(__file__).resolve().parents[2]
if str(_SCRIPTS_ROOT) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_ROOT))
if str(_APP_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(_APP_ROOT / "src"))

from operations.gates import AREAS, STAGES, run_area_stage
from operations.gates.python_area import ensure_project_python

PIPELINE_STAGES = ("lint", "validate", "security", "test", "build")


def main() -> int:
    """Processa a entrada da CLI e sinaliza o resultado pelo código de saída."""
    parser = argparse.ArgumentParser(description="Gates de qualidade")
    parser.add_argument("--area", choices=[*AREAS, "all"], default="all")
    parser.add_argument("--stage", choices=STAGES, default="all")
    parser.add_argument("--coverage-fail-under", type=int, choices=[100], default=100)
    parser.add_argument("--light-clean", action="store_true")
    args = parser.parse_args()

    areas = AREAS if args.area == "all" else (args.area,)
    if args.stage in {"clean", "pytest"} and args.area == "all":
        areas = ("python",)
    stages = PIPELINE_STAGES if args.stage in {"all", "pipeline"} else (args.stage,)
    for stage in stages:
        for area in areas:
            print(f"[{stage} | {area}]", flush=True)
            try:
                if area == "python":
                    ensure_project_python(stage)
                previous_cwd = Path.cwd()
                os.chdir(_APP_ROOT if area == "python" else _APP_ROOT.parent)
                try:
                    run_area_stage(area, stage, light_clean=args.light_clean)
                finally:
                    os.chdir(previous_cwd)
            except SystemExit as error:
                if error.code:
                    print(
                        f"[ERRO] {stage} | {area}: código {error.code}", file=sys.stderr
                    )
                raise
            except (
                OSError,
                ValueError,
                KeyError,
                RuntimeError,
                subprocess.CalledProcessError,
            ) as error:
                print(f"[ERRO] {stage} | {area}: {error}", file=sys.stderr)
                return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
