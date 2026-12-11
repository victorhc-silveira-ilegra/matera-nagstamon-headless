from __future__ import annotations

from datetime import datetime
from typing import Protocol


class ClockPort(Protocol):
    """Define a origem do instante atual para as regras temporais."""

    def now(self) -> datetime:
        """Fornece o instante atual ao chamador."""
        ...
