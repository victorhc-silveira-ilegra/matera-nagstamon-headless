from __future__ import annotations

from typing import Protocol


class AlertSoundPort(Protocol):
    """Define como sinalizar por áudio a chegada de um novo alerta."""

    def play_new_alert(self) -> None:
        """Dispara a notificação sonora configurada para um novo alerta."""
        ...
