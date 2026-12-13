"""Fornece os módulos do orquestrador aos testes, sem instalar os scripts."""

import importlib
from pathlib import Path
from types import ModuleType

import pytest


@pytest.fixture
def gates(monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "scripts"))
    return importlib.import_module("operations.gates")
