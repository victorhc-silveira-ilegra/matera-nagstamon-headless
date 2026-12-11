from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> int:
    """Falha se o CodeQL não produzir análise ou encontrar risco alto."""
    reports = sorted(Path(sys.argv[1]).glob("*.sarif"))
    if not reports:
        raise RuntimeError("O CodeQL não produziu relatório SARIF.")
    failures = 0
    for report in reports:
        runs = json.loads(report.read_text(encoding="utf-8"))["runs"]
        if not runs:
            raise RuntimeError(f"Relatório sem análise: {report}")
        for run in runs:
            tool = run["tool"]
            components = [tool["driver"], *tool.get("extensions", [])]
            rules = {
                rule["id"]: rule
                for component in components
                for rule in component.get("rules", [])
            }
            for result in run.get("results", []):
                rule_id = result["ruleId"]
                properties = rules.get(rule_id, {}).get("properties", {})
                severity = float(properties.get("security-severity", 0))
                if severity >= 7 or result.get("level") == "error":
                    locations = result.get("locations", [])
                    source = (
                        locations[0].get("physicalLocation", {}) if locations else {}
                    )
                    uri = source.get("artifactLocation", {}).get("uri", "")
                    line = source.get("region", {}).get("startLine", 0)
                    print(f"{rule_id} {uri}:{line} (severidade {severity})")
                    failures += 1
    print(f"CodeQL: {failures} achado(s) bloqueante(s).")
    return int(failures > 0)


if __name__ == "__main__":
    raise SystemExit(main())
