from __future__ import annotations

import threading
from datetime import datetime, timedelta


class InMemoryAlertDispatchLedger:
    """Mantém as reservas de entrega em memória durante o processo."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._claims: dict[str, datetime] = {}

    def try_claim(
        self,
        *,
        fingerprint: str,
        now: datetime,
        window_minutes: int,
        started_at: datetime | None = None,
    ) -> bool:
        """Tenta reservar uma chave de alerta para evitar o envio duplicado."""
        _ = window_minutes
        with self._lock:
            claimed_at = self._claims.get(fingerprint)
            if claimed_at is not None and (
                started_at is None or started_at <= claimed_at + timedelta(seconds=60)
            ):
                return False
            self._claims[fingerprint] = now
            return True

    def confirm(
        self,
        *,
        fingerprint: str,
        now: datetime,
        meta: dict[str, str] | None = None,
    ) -> None:
        """Confirma a reserva depois que a entrega foi concluída."""
        with self._lock:
            if fingerprint in self._claims:
                self._claims[fingerprint] = now

    def release(self, *, fingerprint: str) -> None:
        """Libera uma reserva para que um próximo ciclo possa tentar o envio."""
        with self._lock:
            self._claims.pop(fingerprint, None)

    def reconcile_active(
        self,
        *,
        active_fingerprints: frozenset[str],
        now: datetime,
        window_minutes: int,
        polled_servers: frozenset[str] | None = None,
    ) -> list[dict[str, str]]:
        """Reconcilia as chaves do registro com os alertas ainda ativos."""
        _ = polled_servers
        cutoff = now - timedelta(minutes=window_minutes)
        with self._lock:
            expired = [
                key
                for key, claimed_at in self._claims.items()
                if key not in active_fingerprints and claimed_at <= cutoff
            ]
            for key in expired:
                self._claims.pop(key, None)
        return []
