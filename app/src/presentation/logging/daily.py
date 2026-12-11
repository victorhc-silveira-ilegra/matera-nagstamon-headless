from __future__ import annotations

import re
import sys
from collections.abc import Callable
from datetime import date, datetime
from pathlib import Path
from typing import TextIO
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

DAILY_LOG_PREFIX = "nagstamon-"
DAILY_LOG_SUFFIX = ".log"
DEFAULT_LOG_TIMEZONE = "America/Sao_Paulo"
NOISE_EVENT_LINE = re.compile(
    r" (WARNING|ERROR|DEBUG|CRITICAL) event="
    r'|"level": "(WARNING|ERROR|DEBUG|CRITICAL)"'
)


def resolve_log_timezone(name: str | None) -> ZoneInfo:
    """Resolve o fuso horário usado na rotação dos arquivos diários."""
    raw = (name or "").strip() or DEFAULT_LOG_TIMEZONE
    try:
        return ZoneInfo(raw)
    except (ZoneInfoNotFoundError, KeyError, ValueError):
        return ZoneInfo(DEFAULT_LOG_TIMEZONE)


def daily_log_name(day: date) -> str:
    """Calcula o nome do arquivo de log para o dia de referência."""
    return f"{DAILY_LOG_PREFIX}{day.isoformat()}{DAILY_LOG_SUFFIX}"


def is_noise_event_line(line: str) -> bool:
    """Identifica mensagens que podem ser omitidas da saída operacional."""
    return NOISE_EVENT_LINE.search(line) is not None


def stale_daily_log_paths(logs_dir: Path, today: date) -> list[Path]:
    """Lista os arquivos diários elegíveis para remoção pela retenção."""
    keep = daily_log_name(today)
    if not logs_dir.is_dir():
        return []
    stale: list[Path] = []
    for child in logs_dir.iterdir():
        if child.name in {".gitkeep", keep}:
            continue
        stale.append(child)
    return stale


class DailyLogFile:
    """Encaminha a escrita ao arquivo correspondente ao dia atual."""

    def __init__(
        self,
        directory: Path,
        timezone: ZoneInfo,
        *,
        clock: Callable[[], datetime] | None = None,
    ) -> None:
        self._directory = directory
        self._timezone = timezone
        self._clock = clock
        self._day: date | None = None
        self._handle: TextIO | None = None

    def _now(self) -> datetime:
        if self._clock is not None:
            return self._clock()
        return datetime.now(self._timezone)

    def write(self, data: str) -> int:
        """Encaminha o conteúdo ao destino configurado."""
        if not data:
            return 0
        self._ensure()
        assert self._handle is not None
        written = self._handle.write(data)
        self._handle.flush()
        return written

    def flush(self) -> None:
        """Entrega os dados pendentes aos destinos de log configurados."""
        if self._handle is not None:
            self._handle.flush()

    def close(self) -> None:
        """Fecha o destino de log e encerra o uso do recurso."""
        if self._handle is None:
            return
        self._handle.close()
        self._handle = None
        self._day = None

    def _ensure(self) -> None:
        today = self._now().astimezone(self._timezone).date()
        if self._handle is not None and today == self._day:
            return
        self.close()
        self._directory.mkdir(parents=True, exist_ok=True)
        path = self._directory / daily_log_name(today)
        self._handle = path.open("a", encoding="utf-8")
        self._day = today


class TeeStream:
    """Replica a saída para o terminal e para o arquivo de log."""

    def __init__(self, primary: TextIO, secondary: DailyLogFile) -> None:
        self._primary = primary
        self._secondary = secondary
        self._pending = ""

    def write(self, data: str) -> int:
        """Encaminha o conteúdo ao destino configurado."""
        self._primary.write(data)
        self._pending += data
        while "\n" in self._pending:
            line, self._pending = self._pending.split("\n", 1)
            if not is_noise_event_line(line):
                self._secondary.write(f"{line}\n")
        return len(data)

    def flush(self) -> None:
        """Entrega os dados pendentes aos destinos de log configurados."""
        self._primary.flush()
        if self._pending:
            if not is_noise_event_line(self._pending):
                self._secondary.write(self._pending)
            self._pending = ""
        self._secondary.flush()

    def isatty(self) -> bool:
        """Informa se a saída primária está conectada a um terminal."""
        checker = getattr(self._primary, "isatty", None)
        if checker is None:
            return False
        return bool(checker())

    @property
    def encoding(self) -> str:
        """Expõe a codificação da saída primária ao runtime."""
        return str(getattr(self._primary, "encoding", None) or "utf-8")

    @property
    def errors(self) -> str | None:
        """Expõe a política de erro de codificação da saída primária."""
        value = getattr(self._primary, "errors", None)
        return value if isinstance(value, str) else None

    @property
    def closed(self) -> bool:
        """Informa se a saída primária foi fechada."""
        return bool(getattr(self._primary, "closed", False))


def attach_daily_stdio(
    directory: Path,
    timezone: ZoneInfo,
    *,
    stdout: TextIO | None = None,
    stderr: TextIO | None = None,
) -> DailyLogFile:
    """Conecta stdout e stderr à saída diária de logs."""
    daily = DailyLogFile(directory, timezone)
    out = stdout if stdout is not None else sys.stdout
    err = stderr if stderr is not None else sys.stderr
    sys.stdout = TeeStream(out, daily)
    sys.stderr = TeeStream(err, daily)
    return daily
