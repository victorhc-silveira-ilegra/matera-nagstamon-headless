from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from domain.entities.monitor_server import MonitorServer


class ServerConfigPort(Protocol):
    """Define a leitura da configuração e o estado de habilitação dos monitores."""

    def list_enabled(self) -> Sequence[MonitorServer]:
        """Retorna somente os monitores habilitados para o ciclo."""
        ...

    def list_all(self) -> Sequence[MonitorServer]:
        """Retorna todos os monitores conhecidos pela configuração."""
        ...

    def set_enabled(self, name: str, enabled: bool) -> None:
        """Persiste o estado de habilitação do monitor informado."""
        ...
