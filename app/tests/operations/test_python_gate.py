"""Testa os caminhos do gate Python e dos auxiliares do Nagstamon."""

import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import Mock, mock_open

import pytest


@pytest.mark.parametrize(
    ("capacity", "ram", "name", "workers"),
    [
        (None, None, "fallback", 4),
        (2, 7, "ram-8gb", 2),
        (4, 12, "ram-16gb", 4),
        (3, 24, "ram-32gb", 3),
        (12, 64, "ram-64gb", 8),
    ],
)
def test_worker_profiles(gates, monkeypatch, capacity, ram, name, workers):
    module = gates.python_area
    monkeypatch.setattr(module.os, "cpu_count", lambda: capacity)
    monkeypatch.setattr(module, "_available_ram_gb", lambda: ram)
    profile = module.resolve_test_execution_profile()
    assert (profile.name, profile.parallel_workers) == (name, workers)
    assert ("desconhecida" in module.format_profile_summary(profile)) == (ram is None)


@pytest.mark.parametrize(
    ("platform", "meminfo", "failure", "expected"),
    [
        ("linux", "MemTotal: 40000 kB\nMemAvailable: 4194304 kB\n", None, 4.0),
        ("linux", "MemTotal: 40000 kB\n", None, None),
        ("linux", "", OSError("inacessível"), None),
        ("darwin", "", None, None),
    ],
)
def test_worker_memory_detection(
    gates, monkeypatch, platform, meminfo, failure, expected
):
    module = gates.python_area
    open_fixture = (
        Mock(side_effect=failure) if failure else mock_open(read_data=meminfo)
    )
    with monkeypatch.context() as patch:
        patch.setattr(sys, "platform", platform)
        patch.setattr(Path, "open", open_fixture)
        assert module._available_ram_gb() == expected
    assert open_fixture.called == (platform == "linux")


@pytest.mark.parametrize("configuration", [None, "", "venv-project", 23])
def test_virtualenv_candidates(gates, monkeypatch, tmp_path, configuration):
    module = gates.python_area
    monkeypatch.setattr(module, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(module, "APP_ROOT", tmp_path / "app")
    if configuration is not None:
        (tmp_path / "config").mkdir()
        (tmp_path / "config/python.json").write_text(
            json.dumps({"venv_path": configuration})
        )
    directory = configuration if configuration == "venv-project" else ".venv"
    assert module._venv_python_candidates() == [
        tmp_path / directory / "bin/python",
        tmp_path / "app" / directory / "bin/python",
    ]


def test_dependency_probe_handles_missing_and_inaccessible_python(
    gates, monkeypatch, tmp_path
):
    module = gates.python_area
    target = tmp_path / "python"
    assert module._imports_available(target, ())
    assert not module._imports_available(target, ("pytest",))
    target.touch()
    run = Mock(side_effect=[Mock(returncode=0), Mock(returncode=1)])
    monkeypatch.setattr(module.subprocess, "run", run)
    assert module._imports_available(target, ("pytest", "coverage"))
    assert "import coverage" in run.call_args.args[0][-1]
    assert not module._imports_available(target, ("unavailable",))
    monkeypatch.setattr(Path, "exists", Mock(side_effect=OSError("inacessível")))
    assert not module._imports_available(target, ("pytest",))


@pytest.mark.parametrize("mode", ["active", "missing", "fallback", "unknown-stage"])
def test_interpreter_selection(gates, monkeypatch, tmp_path, capsys, mode):
    module = gates.python_area
    target = tmp_path / "project"
    inaccessible = tmp_path / "private"
    target.touch()
    original_exists = Path.exists

    def exists(path):
        if path == inaccessible:
            raise OSError("inacessível")
        return original_exists(path)

    monkeypatch.setattr(Path, "exists", exists)
    monkeypatch.setattr(
        module,
        "_venv_python_candidates",
        lambda: [inaccessible, tmp_path / "missing", Path(sys.executable), target],
    )
    monkeypatch.setattr(
        module,
        "_imports_available",
        lambda path, _: mode == "active" or (mode == "fallback" and path == target),
    )
    launch = Mock(return_value=Mock(returncode=7))
    monkeypatch.setattr(module.subprocess, "run", launch)
    if mode == "active":
        module.ensure_project_python("test")
        launch.assert_not_called()
    else:
        stage = "inexistente" if mode == "unknown-stage" else "test"
        with pytest.raises(SystemExit) as exc:
            module.ensure_project_python(stage)
        assert exc.value.code == (7 if mode == "fallback" else 1)
        assert launch.called == (mode == "fallback")
        assert ("Dependencias ausentes" in capsys.readouterr().out) == (
            mode == "missing"
        )


@pytest.mark.parametrize("mode", ["non-linux", "trim", "missing-symbol", "unavailable"])
def test_memory_release(gates, monkeypatch, mode):
    module = gates.python_area
    collect = Mock()
    library = Mock()
    if mode in {"unavailable", "missing-symbol"}:
        library.side_effect = OSError if mode == "unavailable" else AttributeError
    with monkeypatch.context() as patch:
        patch.setattr(module.gc, "collect", collect)
        patch.setattr(module.ctypes, "CDLL", library)
        patch.setattr(sys, "platform", "darwin" if mode == "non-linux" else "linux")
        module._release_parent_memory()
    collect.assert_called_once()
    assert library.called == (mode != "non-linux")
    if mode == "trim":
        library.return_value.malloc_trim.assert_called_once_with(0)


@pytest.mark.parametrize(
    ("verbose", "code", "stdout", "stderr"),
    [
        ("1", 0, "", ""),
        ("0", 0, "", ""),
        ("0", 2, "stdout", "stderr"),
        ("0", 3, "", ""),
    ],
)
def test_subprocess_diagnostics(
    gates, monkeypatch, capsys, tmp_path, verbose, code, stdout, stderr
):
    module = gates.python_area
    monkeypatch.setenv("NAGSTAMON_TEST_VERBOSE", verbose)
    run = Mock(
        return_value=subprocess.CompletedProcess(["fixture"], code, stdout, stderr)
    )
    monkeypatch.setattr(module.subprocess, "run", run)
    if code:
        with pytest.raises(subprocess.CalledProcessError) as exc:
            module._run_subprocess(["fixture"], cwd=tmp_path, env={})
        assert exc.value.returncode == code
        assert exc.value.stderr == stderr
    else:
        module._run_subprocess(["fixture"], cwd=tmp_path, env={})
    assert run.call_args.kwargs["check"] == (verbose == "1")
    output = capsys.readouterr().out
    if stdout:
        assert stdout in output and stderr in output


def test_python_lint_security_structure_and_validate(gates, monkeypatch, tmp_path):
    module = gates.python_area
    monkeypatch.setattr(module, "APP_ROOT", tmp_path)
    command = Mock()
    tool = Mock()
    monkeypatch.setattr(module, "run_cmd", command)
    monkeypatch.setattr(module, "run_tool", tool)
    source = tmp_path / "src/module.py"
    source.parent.mkdir()
    source.write_text("value = 1")
    module.lint()
    module.security()
    module.validate()
    modules = [call.args[0] for call in tool.call_args_list]
    assert "ruff" in modules and "pip_audit" in modules and "interrogate" in modules
    assert any(
        call.kwargs["description"].startswith("Import smoke")
        for call in command.call_args_list
    )
    source.write_text("value = 1\n" * 3)
    with pytest.raises(SystemExit):
        module.stage_structure(max_lines=2)


def test_clean_preserves_egg_info_when_light(gates, monkeypatch, tmp_path):
    module = gates.python_area
    monkeypatch.setattr(module, "APP_ROOT", tmp_path / "app")
    monkeypatch.setattr(module, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(module, "clean_named_caches", Mock())
    monkeypatch.setattr(module, "clean_python_artifacts", Mock())
    from presentation.logging import daily

    stale_log = tmp_path / "logs/old.log"
    stale_log.parent.mkdir()
    stale_log.touch()
    logs = Mock(return_value=[stale_log])
    monkeypatch.setattr(daily, "stale_daily_log_paths", logs)
    stray = tmp_path / "app/pytest-cache-files-fixture"
    stray.parent.mkdir()
    stray.touch()
    egg_info = tmp_path / "app/src/nagstamon_headless.egg-info"
    egg_info.mkdir(parents=True)
    module.stage_clean(light=True)
    assert not stray.exists() and not stale_log.exists()
    assert egg_info.is_dir()
    stale_log.parent.rmdir()
    logs.return_value = []
    module.stage_clean()
    assert not egg_info.exists()
    module.stage_clean()


@pytest.mark.parametrize(
    ("branch", "count", "missing_lines", "missing_arcs"),
    [
        (True, 20, 0, 0),
        (False, 20, 0, 0),
        (True, 0, 0, 0),
        (True, 20, 1, 0),
        (True, 20, 0, 1),
    ],
)
def test_application_coverage_checks_raw_counts(
    gates, monkeypatch, tmp_path, branch, count, missing_lines, missing_arcs
):
    module = gates.python_area
    monkeypatch.setattr(module, "APP_ROOT", tmp_path)
    monkeypatch.setattr(module, "_available_ram_gb", lambda: None)
    monkeypatch.setattr(module, "_release_parent_memory", Mock())
    for name in (".coverage", ".coverage.worker"):
        (tmp_path / name).touch()

    def cover(command, *, cwd, env):
        assert cwd == tmp_path
        assert not list(tmp_path.glob(".coverage*"))
        assert env["PYTHONDONTWRITEBYTECODE"] == "1"
        output = Path(
            next(
                arg.split("json:", 1)[1]
                for arg in command
                if arg.startswith("--cov-report=json:")
            )
        )
        output.write_text(
            json.dumps(
                {
                    "meta": {"branch_coverage": branch},
                    "totals": {
                        "num_statements": count,
                        "missing_lines": missing_lines,
                        "missing_branches": missing_arcs,
                    },
                }
            )
        )

    commands = Mock()
    monkeypatch.setattr(module, "_run_subprocess", cover)
    monkeypatch.setattr(module, "run_cmd", commands)
    if branch and count and not missing_lines and not missing_arcs:
        module.test()
        assert [call.kwargs["description"] for call in commands.call_args_list] == [
            "Cobertura do diff",
            "Mutmut",
        ]
    else:
        with pytest.raises(RuntimeError, match="deve ser 100%"):
            module.test()
        commands.assert_not_called()


def test_python_build_validates_metadata_and_smokes_wheel(gates, monkeypatch, tmp_path):
    module = gates.python_area
    monkeypatch.setattr(module, "APP_ROOT", tmp_path)
    metadata = tmp_path / "pyproject.toml"
    metadata.write_text("[project]\n")
    with pytest.raises(SystemExit):
        module.build()
    metadata.write_text(
        '[project]\nname = "fixture"\nversion = "1"\nrequires-python = ">=3.13"\n'
    )
    stages = []

    def execute(command, *, description, cwd):
        stages.append(description)
        if description == "python -m build":
            output = Path(command[-1])
            (output / "fixture.whl").touch()
            (output / "runtime").mkdir()

    monkeypatch.setattr(module, "run_cmd", execute)
    module.build()
    assert (tmp_path / "dist/fixture.whl").exists()
    assert stages[-1] == "Smoke do wheel instalado"
