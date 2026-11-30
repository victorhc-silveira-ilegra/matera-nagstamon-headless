from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime, time
from zoneinfo import ZoneInfo

import pytest

from domain.entities.alert import Alert
from domain.entities.severity import Severity
from domain.services.operational_view import render_heartbeat, render_resolved_alert

NOW = datetime(2026, 11, 30, 19, 11, 2, tzinfo=UTC)
SP_TZ = ZoneInfo("America/Sao_Paulo")

ELIGIBLE_ALERTS = (
    Alert(
        server="coopercard-prd-mp-s",
        severity=Severity("warning"),
        alertname="ORACLE",
        host="db-prd",
        app="oracle",
        desc="warning",
    ),
    Alert(
        server="mercadobitcoin-meubank-mb-prd-mp-s",
        severity=Severity("critical"),
        alertname="CHECK JAVA APPS",
        host="tomcat-prd",
        app="backoffice",
        desc="failure",
    ),
    Alert(
        server="travelex-hml-mp-s",
        severity=Severity("critical"),
        alertname="APP HEALTH",
        host="tomcat-hml",
        app="backoffice",
        desc="failure",
    ),
)


@pytest.mark.parametrize(
    ("duration", "expected"),
    [
        (None, "--"),
        (-1, "--"),
        (0, "menos de 1 minuto"),
        (1, "1 minuto"),
        (42, "42 minutos"),
    ],
)
@pytest.mark.parametrize("timezone", [SP_TZ, None])
def test_resolved_alert_is_compact_and_reports_time_since_dispatch(
    duration: int | None, expected: str, timezone: ZoneInfo | None
) -> None:
    text = render_resolved_alert(
        server="travelex-hml-mp-s",
        target="backoffice_tomcat",
        incident_id="travelex-hml-mp-s\0CHECK JAVA APPS\0backoffice_tomcat",
        display_incident_id="travelex-hml-mp-s/CHECK JAVA APPS/hml-backoffice_tomcat",
        resolved_at=NOW,
        duration_minutes=duration,
        timezone=timezone,
    )
    assert text == (
        "*Cliente:* TRAVELEX\n"
        "*Status:* RESOLVIDO\n"
        "*Ambiente:* HML\n"
        "*Monitor:* travelex-hml-mp-s\n"
        "*Alvo:* backoffice_tomcat\n"
        "*Detalhes:* Alerta ausente na coleta atual do monitor.\n"
        "*Resolução detectada em:* 30/11/2026 - 16:11:02\n"
        f"*Tempo desde o envio do alerta:* {expected}\n"
        "*Fuso horário:* America/Sao_Paulo\n"
        "*ID do incidente:* travelex-hml-mp-s/CHECK JAVA APPS/hml-backoffice_tomcat"
    )
    assert all(line.startswith("*") and ":* " in line for line in text.splitlines())


def test_resolved_alert_handles_missing_metadata_and_embedded_markup() -> None:
    text = render_resolved_alert(
        server="cliente-novo",
        target="'pod-*x*\napi'",
        incident_id="",
        resolved_at=NOW,
    )
    assert text.startswith(
        "*Cliente:* CLIENTE-NOVO\n*Status:* RESOLVIDO\n*Ambiente:* --\n"
    )
    assert "*Alvo:* pod-x api\n" in text
    assert text.endswith("*Referência do registro:* --")
    assert "\n\n" not in text


@pytest.mark.parametrize("timezone", [SP_TZ, None])
def test_render_heartbeat(timezone: ZoneInfo | None) -> None:
    text = render_heartbeat(
        servers_count=95,
        alerts=ELIGIBLE_ALERTS,
        published_count=1,
        window_start=time(13, 30),
        window_end=time(18, 30),
        checked_at=NOW,
        timezone=timezone,
    )
    assert text == (
        "*Status:* MONITORAMENTO EM EXECUÇÃO\n"
        "*Aplicação:* Nagstamon Headless\n"
        "*Verificação:* 30/11/2026 - 16:11:02\n"
        "*Fuso horário:* America/Sao_Paulo\n"
        "*Janela de notificações:* 13:30 às 18:30\n"
        "*Monitores configurados:* 95\n"
        "*Alertas elegíveis:* 3\n"
        "*Alertas enviados neste ciclo:* 1\n"
        "*Critério:* Alertas após filtros e carência SLA.\n"
        "*Clientes com alertas:* COOPERCARD, MERCADO BITCOIN, TRAVELEX"
    )
    assert all(line.startswith("*") and ":* " in line for line in text.splitlines())


def test_legacy_resolution_labels_internal_key_as_record_reference() -> None:
    text = render_resolved_alert(
        server="travelex-hml-mp-s",
        target="backoffice_tomcat",
        incident_id="travelex-hml-mp-s\0CHECK JAVA APPS\0app\0host-hml",
        resolved_at=NOW,
    )
    assert "*ID do incidente:*" not in text
    assert text.endswith(
        "*Referência do registro:* travelex-hml-mp-s/CHECK JAVA APPS/app/host-hml"
    )
    assert "\0" not in text


@pytest.mark.parametrize("count", [0, 5, 7])
def test_heartbeat_lists_clients_once_without_individual_alerts(count: int) -> None:
    alerts = tuple(
        replace(ELIGIBLE_ALERTS[0], alertname=f"Check {index}")
        for index in range(count)
    )
    text = render_heartbeat(
        servers_count=95,
        alerts=alerts,
        published_count=0,
        window_start=time(13, 30),
        window_end=time(18, 30),
        checked_at=NOW,
    )
    assert f"*Alertas elegíveis:* {count}\n" in text
    assert not any(line.startswith("*Alerta ") for line in text.splitlines())
    assert "*Alertas enviados neste ciclo:* 0\n" in text
    assert "\n\n" not in text
    assert text.endswith(
        "*Clientes com alertas:* Nenhum"
        if count == 0
        else "*Clientes com alertas:* COOPERCARD"
    )
    assert "*Demais alertas elegíveis:*" not in text
    assert "*Prévia dos alertas:*" not in text
