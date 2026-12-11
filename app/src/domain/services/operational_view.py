from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime, time
from zoneinfo import ZoneInfo

from domain.entities.alert import Alert
from domain.services.alert_view import (
    DISPLAY_TIMEZONE,
    MISSING,
    display_value,
    environment_from_names,
    format_clock_time,
    labeled_value,
)
from domain.services.client_names import client_display_name


def _dispatch_elapsed(minutes: int | None) -> str:
    if minutes is None or minutes < 0:
        return MISSING
    if minutes == 0:
        return "menos de 1 minuto"
    unit = "minuto" if minutes == 1 else "minutos"
    return f"{minutes} {unit}"


def render_resolved_alert(
    *,
    server: str,
    target: str,
    incident_id: str,
    display_incident_id: str = "",
    environment: str = "",
    resolved_at: datetime,
    duration_minutes: int | None = None,
    timezone: ZoneInfo | None = None,
) -> str:
    """Produz o texto operacional para uma ocorrência encerrada."""
    zone = timezone or DISPLAY_TIMEZONE
    identifier_label = (
        "ID do incidente" if display_incident_id else "Referência do registro"
    )
    identifier = display_incident_id or incident_id.replace("\0", "/")
    return "\n".join(
        [
            labeled_value("Cliente", client_display_name(display_value(server))),
            labeled_value("Status", "RESOLVIDO"),
            labeled_value(
                "Ambiente", environment or environment_from_names(server, target)
            ),
            labeled_value("Monitor", display_value(server)),
            labeled_value("Alvo", display_value(target)),
            labeled_value("Detalhes", "Alerta ausente na coleta atual do monitor."),
            labeled_value(
                "Resolução detectada em", format_clock_time(resolved_at, zone)
            ),
            labeled_value(
                "Tempo desde o envio do alerta", _dispatch_elapsed(duration_minutes)
            ),
            labeled_value("Fuso horário", zone.key),
            labeled_value(identifier_label, display_value(identifier)),
        ]
    )


def render_heartbeat(
    *,
    servers_count: int,
    alerts: Sequence[Alert],
    published_count: int,
    window_start: time,
    window_end: time,
    checked_at: datetime,
    timezone: ZoneInfo | None = None,
) -> str:
    """Produz o texto de confirmação de atividade do monitoramento."""
    zone = timezone or DISPLAY_TIMEZONE
    clients = sorted(
        {client_display_name(display_value(alert.server)) for alert in alerts}
    )
    return "\n".join(
        [
            labeled_value("Status", "MONITORAMENTO EM EXECUÇÃO"),
            labeled_value("Aplicação", "Nagstamon Headless"),
            labeled_value("Verificação", format_clock_time(checked_at, zone)),
            labeled_value("Fuso horário", zone.key),
            labeled_value(
                "Janela de notificações", f"{window_start:%H:%M} às {window_end:%H:%M}"
            ),
            labeled_value("Monitores configurados", str(servers_count)),
            labeled_value("Alertas elegíveis", str(len(alerts))),
            labeled_value("Alertas enviados neste ciclo", str(published_count)),
            labeled_value("Critério", "Alertas após filtros e carência SLA."),
            labeled_value(
                "Clientes com alertas", ", ".join(clients) if clients else "Nenhum"
            ),
        ]
    )
