from __future__ import annotations

from datetime import UTC, datetime


class SystemClock:
    """Obtém da máquina o instante atual usado pelo monitoramento."""

    def now(self) -> datetime:
        """Fornece o instante atual ao chamador."""
        return datetime.now(UTC)
