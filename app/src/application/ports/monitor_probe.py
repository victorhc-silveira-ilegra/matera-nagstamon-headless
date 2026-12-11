from __future__ import annotations

from typing import Protocol

from domain.entities.monitor_server import MonitorServer


class MonitorProbePort(Protocol):
    """Define a verificação de conectividade de um servidor monitorado."""

    def probe(self, server: MonitorServer) -> bool:
        """Verifica o acesso ao monitor e retorna o resultado da tentativa."""
        ...
