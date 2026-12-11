from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from domain.entities.alert import Alert
from domain.entities.monitor_server import MonitorServer


class MonitorClientPort(Protocol):
    """Define a coleta de alertas de um conjunto de monitores."""

    def fetch_all(self, servers: Sequence[MonitorServer]) -> Sequence[Alert]:
        """Reúne alertas de todos os monitores recebidos."""
        ...
