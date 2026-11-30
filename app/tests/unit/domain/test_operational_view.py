from __future__ import annotations

from datetime import UTC, datetime, time
from zoneinfo import ZoneInfo

import pytest

from domain.services.operational_view import render_heartbeat, render_resolved_alert

NOW = datetime(2026, 8, 14, 17, 30, 0, tzinfo=UTC)
SP_TZ = ZoneInfo("America/Sao_Paulo")


def test_render_resolved_alert_with_duration() -> None:
    text = render_resolved_alert(
        server="core-nagios",
        target="db-cluster",
        incident_id="core/Disk/db01",
        resolved_at=NOW,
        duration_minutes=42,
        timezone=SP_TZ,
    )
    assert (
        text == "[RESOLVIDO] core-nagios / db-cluster normalizado após 42 minutos.\n"
        "Horário da resolução: 14/08/2026 - 14:30:00"
    )


def test_render_resolved_alert_without_duration() -> None:
    text = render_resolved_alert(
        server="am",
        target="pod-x",
        incident_id="am/k8s/pod-x",
        resolved_at=NOW,
        duration_minutes=None,
    )
    assert "[RESOLVIDO] am / pod-x normalizado.\n" in text
    assert "Horário da resolução: 14/08/2026 - 14:30:00" in text


@pytest.mark.parametrize("timezone", [SP_TZ, None])
def test_render_heartbeat(timezone: ZoneInfo | None) -> None:
    text = render_heartbeat(
        servers_count=95,
        alerts_count=3,
        published_count=1,
        window_start=time(13, 30),
        window_end=time(18, 30),
        checked_at=NOW,
        timezone=timezone,
    )
    assert text == (
        "*STATUS DO MONITOR*\n"
        "Nagstamon Headless | Monitoramento em execução\n"
        "\n"
        "*Verificação:* 14/08/2026 - 14:30:00\n"
        "*Fuso horário:* America/Sao_Paulo\n"
        "*Janela de notificações:* 13:30 às 18:30\n"
        "\n"
        "*RESUMO DO CICLO*\n"
        "*Monitores configurados:* 95\n"
        "*Alertas elegíveis:* 3\n"
        "*Alertas enviados neste ciclo:* 1\n"
        "\n"
        "Alertas elegíveis atendem aos filtros e à carência SLA."
    )
