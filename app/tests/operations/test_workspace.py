"""Valida o despacho do workspace e o contrato dos gates de infraestrutura."""

import importlib
import runpy
import shutil
import subprocess
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

ROOT = Path(__file__).resolve().parents[3]


@pytest.mark.parametrize(
    ("args", "area", "stage", "light"),
    [
        (["--stage", "clean", "--light-clean"], "python", "clean", True),
        (["--stage", "pytest"], "python", "pytest", False),
        (["--area", "scripts", "--stage", "build"], "scripts", "build", False),
        (["--area", "github", "--stage", "pipeline"], "github", "pipeline", False),
    ],
)
def test_workspace_dispatch(gates, monkeypatch, args, area, stage, light):
    module = importlib.import_module("operations.clean_workspace")
    dispatch = Mock()
    prepare = Mock()
    monkeypatch.setattr(module, "run_area_stage", dispatch)
    monkeypatch.setattr(module, "ensure_project_python", prepare)
    monkeypatch.setattr(sys, "argv", ["workspace", *args])
    previous = Path.cwd()
    assert module.main() == 0
    assert Path.cwd() == previous
    assert prepare.called == (area == "python")
    if stage == "pipeline":
        assert [call.args[1] for call in dispatch.call_args_list] == list(
            module.PIPELINE_STAGES
        )
    else:
        dispatch.assert_called_once_with(area, stage, light_clean=light)


@pytest.mark.parametrize("status", [0, 2])
def test_workspace_explicit_exit_restores_cwd(gates, monkeypatch, capsys, status):
    module = importlib.import_module("operations.clean_workspace")
    monkeypatch.setattr(module, "run_area_stage", Mock(side_effect=SystemExit(status)))
    monkeypatch.setattr(
        sys, "argv", ["workspace", "--area", "scripts", "--stage", "test"]
    )
    previous = Path.cwd()
    with pytest.raises(SystemExit) as exc:
        module.main()
    assert exc.value.code == status
    assert bool(capsys.readouterr().err) == bool(status)
    assert Path.cwd() == previous


def test_workspace_cli_reports_failure(gates, monkeypatch, capsys):
    monkeypatch.setattr(
        gates, "run_area_stage", Mock(side_effect=OSError("falha de ferramenta"))
    )
    monkeypatch.setattr(
        sys, "argv", ["workspace", "--area", "scripts", "--stage", "test"]
    )
    added = {str(ROOT / "app/scripts"), str(ROOT / "app/src")}
    monkeypatch.setattr(sys, "path", [item for item in sys.path if item not in added])
    with pytest.raises(SystemExit) as exc:
        runpy.run_path(
            str(ROOT / "app/scripts/operations/clean_workspace.py"), run_name="__main__"
        )
    assert exc.value.code == 1
    assert "test | scripts: falha de ferramenta" in capsys.readouterr().err


def test_dispatch_rejects_unknown_area_or_stage(gates):
    for area, stage in [("outro", "test"), ("docker", "clean")]:
        with pytest.raises(SystemExit) as exc:
            gates.run_area_stage(area, stage)
        assert exc.value.code == 1


def test_dispatch_forwards_python_options(gates, monkeypatch):
    clean, test, validate = Mock(), Mock(), Mock()
    monkeypatch.setitem(gates._DISPATCH["python"], "clean", clean)
    monkeypatch.setitem(gates._DISPATCH["python"], "test", test)
    gates.run_area_stage("python", "clean", light_clean=True)
    gates.run_area_stage("python", "test", coverage_fail_under=100)
    monkeypatch.setitem(gates._DISPATCH["scripts"], "validate", validate)
    gates.run_area_stage("scripts", "validate")
    validate.assert_called_once_with()
    clean.assert_called_once_with(light=True)
    test.assert_called_once_with(100)


def test_common_subprocess_options(gates, monkeypatch, tmp_path, capsys):
    common = importlib.import_module("operations.gates.common")
    launch = Mock()
    monkeypatch.setattr(subprocess, "run", launch)
    for verbose in (False, True):
        monkeypatch.setattr(common, "_VERBOSE", verbose)
        common.run_tool("tool", ["check"], "verificação")
        common.run_cmd(
            ["binary"],
            description="comando",
            cwd=tmp_path,
            env={"TEST": "1"},
            check=False,
        )
        assert launch.call_args.kwargs["cwd"] == tmp_path
        assert launch.call_args.kwargs["env"] == {"TEST": "1"}
        common.run_cmd(["binary"], description="padrão")
        assert launch.call_args.kwargs["cwd"] == common.REPO_ROOT
        assert bool(capsys.readouterr().out.count("Command:")) == verbose
    monkeypatch.setattr(
        shutil, "which", lambda name: f"/fixture/{name}" if name == "found" else None
    )
    assert common.require_binary("found") == "/fixture/found"
    with pytest.raises(SystemExit):
        common.require_binary("missing")


def test_common_cleanup_respects_scope(gates, tmp_path, capsys):
    common = importlib.import_module("operations.gates.common")
    safe = common.build_safe_remove()
    (tmp_path / "dist").mkdir()
    cache = tmp_path / "cache.pyc"
    cache.touch()
    (tmp_path / "nested/__pycache__").mkdir(parents=True)
    untouched = tmp_path / ".venv/ref.pyo"
    untouched.parent.mkdir()
    untouched.touch()
    ordinary = tmp_path / "source.py"
    ordinary.touch()
    common.clean_named_caches(tmp_path, safe)
    common.clean_python_artifacts(tmp_path, safe)
    assert not (tmp_path / "dist").exists()
    assert not cache.exists()
    assert not (tmp_path / "nested/__pycache__").exists()
    assert ordinary.exists() and untouched.exists()
    safe(tmp_path / "missing")
    assert "Erro ao remover" in capsys.readouterr().out


def test_docker_stages_check_flags_and_missing_inputs(gates, monkeypatch, tmp_path):
    module = gates.docker_area
    monkeypatch.setattr(module, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(module, "DOCKER_DIR", tmp_path)
    commands = Mock()
    monkeypatch.setattr(module, "run_cmd", commands)
    monkeypatch.setattr(module, "require_binary", lambda name: name)
    required = [
        tmp_path / "Dockerfile",
        tmp_path / "docker-compose.yml",
        tmp_path / "smoke.sh",
    ]
    monkeypatch.setattr(module, "_REQUIRED", tuple(required))
    monkeypatch.setattr(module, "_DOCKERFILES", (required[0],))
    with pytest.raises(SystemExit):
        module.validate()
    with pytest.raises(SystemExit):
        module.test()
    for path in required:
        path.touch()
    (tmp_path / ".env.example").touch()
    module.validate()
    module.test()
    assert any(
        str(tmp_path / ".env.example") in call.args[0]
        for call in commands.call_args_list
    )
    for configured in (False, True):
        if configured:
            for file in (".env", ".hadolint.yaml", ".trivyignore"):
                (tmp_path / file).touch()
            assert module._resolve_env_file() == tmp_path / ".env"
        commands.reset_mock()
        module.lint()
        module.security()
        assert ("--config" in commands.call_args_list[0].args[0]) == configured
        assert ("--ignorefile" in commands.call_args_list[1].args[0]) == configured
    module.build()
    assert any("none" in call.args[0] for call in commands.call_args_list)


def test_github_workflow_policy(gates, monkeypatch, tmp_path):
    module = gates.github_area
    monkeypatch.setattr(module, "GITHUB_DIR", tmp_path)
    monkeypatch.setattr(module, "REPO_ROOT", tmp_path)
    commands = Mock()
    monkeypatch.setattr(module, "run_cmd", commands)
    monkeypatch.setattr(module, "require_binary", lambda name: name)
    workflow = tmp_path / "workflows/ci.yml"
    monkeypatch.setattr(module, "_REQUIRED_ACTIONS", (workflow,))
    for stage in (module.lint, module.validate, module.build):
        with pytest.raises(SystemExit):
            stage()
    workflow.parent.mkdir()
    workflow.touch()
    (tmp_path / "workflows/directory.yaml").mkdir()
    for name in ("actions/ci", "actions/shared"):
        (tmp_path / name).mkdir(parents=True, exist_ok=True)
    module.lint()
    module.test()
    (tmp_path / "workflows/directory.yaml").rmdir()
    module.build()
    module.security()
    template = tmp_path / "pull_request_template.md"
    template.write_text("## Resumo")
    with pytest.raises(RuntimeError, match="Seção ausente"):
        module.validate()
    template.write_text(
        "## Resumo\n## Motivação\n## Evidências de validação\n## Impacto operacional\n"
    )
    module.validate()
    workflow.write_text('password = "' + 'fixture-value"')
    with pytest.raises(SystemExit):
        module.security()


def test_scripts_checks_operational_coverage_and_missing_files(
    gates, monkeypatch, tmp_path
):
    module = gates.scripts_area
    monkeypatch.setattr(module, "REPO_ROOT", tmp_path)
    shell = tmp_path / "run.sh"
    commands = Mock()
    monkeypatch.setattr(module, "run_cmd", commands)
    monkeypatch.setattr(module, "_MAKEFILE_SCRIPTS", (shell,))
    monkeypatch.setattr(module, "_SCRIPT_GLOBS", ("*.sh",))
    with pytest.raises(SystemExit):
        module.lint()
    with pytest.raises(SystemExit):
        module.validate()
    (tmp_path / "Makefile").touch()
    with pytest.raises(SystemExit):
        module.validate()
    with pytest.raises(SystemExit):
        module.test()
    shell.write_text('password="$FIXTURE_PASSWORD"')
    (tmp_path / "directory.sh").mkdir()
    module.lint()
    module.validate()
    module.security()
    module.build()
    commands.reset_mock()
    module.test()
    assert (
        commands.call_args_list[0].kwargs["description"]
        == "Cobertura Python operacional"
    )
    shell.write_text('password="' + 'fixture-value"')
    with pytest.raises(SystemExit):
        module.security()


def test_application_and_compatibility_launchers(gates, monkeypatch):
    worker = importlib.import_module("presentation.worker.main")
    invoke = Mock()
    monkeypatch.setattr(worker, "main", invoke)
    monkeypatch.syspath_prepend(str(ROOT))
    importlib.import_module("app.run")
    importlib.import_module("run")
    invoke.assert_called_once_with()
    invoke.reset_mock()
    monkeypatch.setattr(
        sys, "path", [entry for entry in sys.path if entry != str(ROOT / "app/src")]
    )
    runpy.run_path(str(ROOT / "app/run.py"), run_name="__main__")
    invoke.assert_called_once_with()
