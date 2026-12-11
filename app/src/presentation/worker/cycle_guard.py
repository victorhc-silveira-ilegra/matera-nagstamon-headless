from __future__ import annotations

import threading


class CycleGuard:
    """Impede a execução simultânea de dois ciclos de monitoramento."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._busy = False

    def try_enter(self) -> bool:
        """Tenta adquirir a exclusividade do ciclo atual."""
        with self._lock:
            if self._busy:
                return False
            self._busy = True
            return True

    def exit(self) -> None:
        """Libera a exclusividade quando o ciclo termina."""
        with self._lock:
            self._busy = False
