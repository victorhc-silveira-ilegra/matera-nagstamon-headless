from __future__ import annotations

from datetime import datetime
from typing import Protocol


class AlertDispatchLedgerPort(Protocol):
    """Define a reserva e a confirmação do envio para deduplicar alertas."""

    def try_claim(
        self,
        *,
        fingerprint: str,
        now: datetime,
        window_minutes: int,
        started_at: datetime | None = None,
    ) -> bool:
        """Tenta reservar uma chave de alerta para evitar o envio duplicado."""
        ...

    def confirm(
        self,
        *,
        fingerprint: str,
        now: datetime,
        meta: dict[str, str] | None = None,
    ) -> None:
        """Confirma a reserva depois que a entrega foi concluída."""
        ...

    def release(self, *, fingerprint: str) -> None:
        """Libera uma reserva para que um próximo ciclo possa tentar o envio."""
        ...

    def reconcile_active(
        self,
        *,
        active_fingerprints: frozenset[str],
        now: datetime,
        window_minutes: int,
        polled_servers: frozenset[str] | None = None,
    ) -> list[dict[str, str]]:
        """Reconcilia as chaves do registro com os alertas ainda ativos."""
        ...
