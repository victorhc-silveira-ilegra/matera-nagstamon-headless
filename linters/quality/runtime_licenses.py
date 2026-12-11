from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main() -> int:
    """Confere se as licenças de runtime pertencem ao inventário revisado."""
    ecosystem = sys.argv[1]
    baseline = json.loads((ROOT / "linters/quality/runtime-licenses.json").read_text())
    approved = set(baseline.values())
    if ecosystem == "pip":
        packages = {row["Name"]: row["License"] for row in json.load(sys.stdin)}
    else:
        packages = {
            name: details.get("license", "UNKNOWN")
            for name, details in json.loads((ROOT / "package-lock.json").read_text())[
                "packages"
            ].items()
            if name and not details.get("dev") and not details.get("devOptional")
        }
    errors = []
    for name, license_name in sorted(packages.items()):
        if (
            not license_name
            or "UNKNOWN" in license_name.upper()
            or license_name not in approved
        ):
            errors.append(f"{name}: {license_name or 'UNKNOWN'}")
    if errors:
        print(
            "Licenças de runtime que exigem revisão:",
            *errors,
            sep="\n",
            file=sys.stderr,
        )
        return 1
    print(f"Inventário de licenças confirmado para {len(packages)} pacotes de runtime.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
