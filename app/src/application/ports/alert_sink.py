from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime
from typing import Protocol

from domain.entities.alert import Alert


class AlertSinkPort(Protocol):
    """Define os destinos para alertas estruturados e mensagens operacionais."""

    def publish(
        self,
        alerts: Sequence[Alert],
        *,
        fetched_at: datetime,
        thread_key: str | None = None,
    ) -> None:
        """Envia o alerta estruturado pelo canal de saída configurado."""
        ...

    def publish_text(
        self,
        text: str,
        *,
        thread_key: str | None = None,
    ) -> None:
        """Envia uma mensagem operacional pelo canal configurado."""
        ...
