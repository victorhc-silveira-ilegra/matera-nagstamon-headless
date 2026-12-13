"""Testa os validadores Python da cadeia de qualidade com entradas locais."""

import importlib.util
import io
import json
import runpy
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from unittest.mock import Mock

import pytest

ROOT = Path(__file__).resolve().parents[3]


def load(name: str) -> ModuleType:
    path = ROOT / "linters" / "quality" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("succeeds", [False, True])
def test_complexity_validator(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, succeeds: bool
) -> None:
    module = load("complexity_gate")
    monkeypatch.setattr(module, "ROOT", tmp_path)
    (tmp_path / "linters/quality").mkdir(parents=True)
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests/sample.py").touch()
    (tmp_path / "subject.py").write_text(
        "def sample(value):\n    if value:\n        return 1\n    return 0\n"
    )
    (tmp_path / "linters/quality/complexity-baseline.json").write_text(
        json.dumps({"subject.py:sample": 2 if succeeds else 1})
    )
    monkeypatch.setattr(
        module.subprocess,
        "check_output",
        Mock(return_value=b"subject.py\0tests/sample.py\0absent.py\0README.md\0"),
    )
    assert module.main() == (0 if succeeds else 1)


@pytest.mark.parametrize(
    ("ecosystem", "bad", "code"),
    [("pip", False, 0), ("pip", True, 1), ("npm", False, 0), ("npm", True, 1)],
)
def test_license_inventory(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    ecosystem: str,
    bad: bool,
    code: int,
) -> None:
    module = load("runtime_licenses")
    monkeypatch.setattr(module, "ROOT", tmp_path)
    (tmp_path / "linters/quality").mkdir(parents=True)
    (tmp_path / "linters/quality/runtime-licenses.json").write_text('{"package":"MIT"}')
    invalid = [
        {"Name": "empty", "License": ""},
        {"Name": "unlisted", "License": "GPL"},
        {"Name": "unknown", "License": "UNKNOWN"},
    ]
    monkeypatch.setattr(
        sys,
        "stdin",
        io.StringIO(
            json.dumps(
                [{"Name": "approved", "License": "MIT"}] + (invalid if bad else [])
            )
        ),
    )
    packages = {
        "": {},
        "node_modules/dev": {"dev": True},
        "node_modules/optional": {"devOptional": True},
        "node_modules/approved": {"license": "MIT"},
    }
    if bad:
        packages["node_modules/unknown"] = {}
    (tmp_path / "package-lock.json").write_text(json.dumps({"packages": packages}))
    monkeypatch.setattr(sys, "argv", ["runtime-licenses", ecosystem])
    assert module.main() == code


@pytest.mark.parametrize("state", ["missing", "empty", "clean", "blocked"])
def test_sarif_gate_reports_policy_result(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    state: str,
) -> None:
    monkeypatch.setattr(sys, "argv", ["sarif_gate", str(tmp_path)])
    if state == "empty":
        (tmp_path / "empty.sarif").write_text('{"runs":[]}')
    if state in {"clean", "blocked"}:
        tool = {
            "driver": {
                "rules": [{"id": "low", "properties": {"security-severity": "2"}}]
            },
            "extensions": [
                {"rules": [{"id": "high", "properties": {"security-severity": "8"}}]}
            ],
        }
        findings: list[dict[str, object]] = [{"ruleId": "low", "level": "warning"}]
        if state == "blocked":
            findings.extend(
                [
                    {
                        "ruleId": "high",
                        "locations": [
                            {
                                "physicalLocation": {
                                    "artifactLocation": {"uri": "fixture.py"},
                                    "region": {"startLine": 3},
                                }
                            }
                        ],
                    },
                    {"ruleId": "unknown", "level": "error"},
                ]
            )
        (tmp_path / "scan.sarif").write_text(
            json.dumps({"runs": [{"tool": tool, "results": findings}]})
        )
    load("sarif_gate")
    path = ROOT / "linters/quality/sarif_gate.py"
    if state in {"missing", "empty"}:
        with pytest.raises(RuntimeError, match="SARIF|sem análise"):
            runpy.run_path(str(path), run_name="__main__")
    else:
        with pytest.raises(SystemExit) as exc:
            runpy.run_path(str(path), run_name="__main__")
        assert exc.value.code == int(state == "blocked")
        if state == "blocked":
            assert "fixture.py:3" in capsys.readouterr().out


def test_validator_entrypoints(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "argv", ["validator", "pip"])
    monkeypatch.setattr(sys, "stdin", io.StringIO("[]"))
    monkeypatch.setattr(subprocess, "check_output", Mock(return_value=b""))
    for name in ("complexity_gate", "runtime_licenses"):
        with pytest.raises(SystemExit) as exc:
            runpy.run_path(
                str(ROOT / f"linters/quality/{name}.py"), run_name="__main__"
            )
        assert exc.value.code == 0


@pytest.mark.parametrize(
    "failure", [None, "files", "branch", "empty-lines", "empty-branches", "line", "arc"]
)
def test_coverage_requires_every_file_and_exact_counts(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, failure: str | None
) -> None:
    module = load("operations_coverage")
    monkeypatch.setattr(module, "ROOT", tmp_path)
    final = tmp_path / "coverage"
    final.mkdir()
    (final / "operations.json").write_text("antigo")
    (final / "operations.xml").write_text("antigo")
    sources: list[str] = []
    for dirname in module.SOURCES:
        source = tmp_path / dirname / "example.py"
        source.parent.mkdir(parents=True)
        source.touch()
        sources.append(source.relative_to(tmp_path).as_posix())
    sources.extend(["run.py", "app/run.py"])
    calls: list[str] = []
    totals = {
        "num_statements": 100000,
        "num_branches": 100000,
        "missing_lines": 0,
        "missing_branches": 0,
    }

    def run(stage: str, data: Path, *args: str) -> None:
        assert data.parent.parent == final
        calls.append(stage)
        if stage == "json":
            if failure == "empty-lines":
                totals["num_statements"] = 0
            if failure == "empty-branches":
                totals["num_branches"] = 0
            if failure == "line":
                totals["missing_lines"] = 1
            if failure == "arc":
                totals["missing_branches"] = 1
            payload = {
                "meta": {"branch_coverage": failure != "branch"},
                "totals": totals,
                "files": dict.fromkeys(sources[:-1] if failure == "files" else sources),
            }
            Path(args[-1]).write_text(json.dumps(payload))
        if stage == "xml":
            Path(args[-1]).write_text("<coverage />")

    monkeypatch.setattr(module, "_coverage", run)
    if failure is None:
        module.main()
        assert calls == ["run", "report", "json", "xml"]
        assert (final / "operations.json").is_file()
        assert (final / "operations.xml").is_file()
    else:
        with pytest.raises(RuntimeError, match="deve ser 100%"):
            module.main()
        assert calls == ["run", "report", "json"]
        assert not list(final.iterdir())


def test_coverage_cli_stops_if_test_command_fails(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    path = ROOT / "linters/quality/operations_coverage.py"
    resolve = Path.resolve

    def locate(self: Path, *args: bool, **kwargs: bool) -> Path:
        if self == path:
            return tmp_path / "linters/quality/operations_coverage.py"
        return resolve(self, *args, **kwargs)

    monkeypatch.setattr(Path, "resolve", locate)
    run = Mock(side_effect=subprocess.CalledProcessError(5, "testes"))
    monkeypatch.setattr(subprocess, "run", run)
    with pytest.raises(subprocess.CalledProcessError):
        runpy.run_path(str(path), run_name="__main__")
    run.assert_called_once()
    assert run.call_args.args[0][3] == "run"
