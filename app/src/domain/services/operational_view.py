from __future__ import annotations

from datetime import datetime, time
from zoneinfo import ZoneInfo

from domain.services.alert_view import (
    DISPLAY_TIMEZONE,
    display_value,
    format_clock_time,
)


def render_resolved_alert(
    *,
    server: str,
    target: str,
    incident_id: str,
    resolved_at: datetime,
    duration_minutes: int | None = None,
    timezone: ZoneInfo | None = None,
) -> str:
    zone = timezone or DISPLAY_TIMEZONE
    clock_str = format_clock_time(resolved_at, zone)
    duration_suffix = (
        f" normalizado após {duration_minutes} minutos."
        if duration_minutes is not None and duration_minutes > 0
        else " normalizado."
    )
    srv = display_value(server)
    tgt = display_value(target)
    return (
        f"[RESOLVIDO] {srv} / {tgt}{duration_suffix}\nHorário da resolução: {clock_str}"
    )


def render_heartbeat(
    *,
    servers_count: int,
    alerts_count: int,
    published_count: int,
    window_start: time,
    window_end: time,
    checked_at: datetime,
    timezone: ZoneInfo | None = None,
) -> str:
    zone = timezone or DISPLAY_TIMEZONE
    clock_str = format_clock_time(checked_at, zone)
    return (
        "*STATUS DO MONITOR*\n"
        "Nagstamon Headless | Monitoramento em execução\n"
        "\n"
        f"*Verificação:* {clock_str}\n"
        f"*Fuso horário:* {zone.key}\n"
        f"*Janela de notificações:* {window_start:%H:%M} às {window_end:%H:%M}\n"
        "\n"
        "*RESUMO DO CICLO*\n"
        f"*Monitores configurados:* {servers_count}\n"
        f"*Alertas elegíveis:* {alerts_count}\n"
        f"*Alertas enviados neste ciclo:* {published_count}\n"
        "\n"
        "Alertas elegíveis atendem aos filtros e à carência SLA."
    )
