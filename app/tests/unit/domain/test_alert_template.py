from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

from domain.entities.alert import Alert
from domain.entities.severity import Severity
from domain.services.alert_view import render_effective_alerts


def test_warning_template_preserves_incident_details_and_bold_labels() -> None:
    timezone = ZoneInfo("America/Sao_Paulo")
    alert = Alert(
        server="coopercard-prd-mp-s",
        severity=Severity("warning"),
        host="prd-backoffice_mp-i-07fba0050e2b895ad",
        alertname="DBA  - CHECK SENHA USUARIO ORACLE ALTERADA",
        app="backoffice",
        desc="Senha de usuário Oracle alterada",
        status_text=(
            "COOPERCARD matera: WARNING - Senha(s) alterada(s) recentemente: "
            "MTRAFSIG_EXTRACTOR(27/11 16:58-por:SYS) MTRAFSIG(27/11 16:58-por:SYS)"
        ),
        duration_str="0d 0h 20m 10s",
        starts_at=datetime(2026, 11, 27, 17, 11, 49, tzinfo=timezone),
    )
    text = render_effective_alerts(
        [alert], datetime(2026, 11, 27, 17, 31, 59, tzinfo=timezone), timezone
    )
    assert text == (
        "*Cliente:* COOPERCARD\n"
        "*Status:* WARNING\n"
        "*Ambiente:* PRD\n"
        "*Monitor:* coopercard-prd-mp-s\n"
        "*Serviço:* DBA  - CHECK SENHA USUARIO ORACLE ALTERADA\n"
        "*Host:* prd-backoffice_mp-i-07fba0050e2b895ad\n"
        "*Detalhes:* COOPERCARD matera: WARNING - Senha(s) alterada(s) recentemente: "
        "MTRAFSIG_EXTRACTOR(27/11 16:58-por:SYS) MTRAFSIG(27/11 16:58-por:SYS)\n"
        "*Início do alarme:* 27/11/2026 - 17:11:49\n"
        "*Horário do envio:* 27/11/2026 - 17:31:59\n"
        "*Duração no Nagstamon:* 0d 0h 20m 10s\n"
        "*Fuso horário:* America/Sao_Paulo\n"
        "*Criticidade SLA:* Baixo (Carência: 20m)\n"
        "*Tempo decorrido (SLA):* 20m\n"
        "*ID do incidente:* coopercard-prd-mp-s/"
        "DBA  - CHECK SENHA USUARIO ORACLE ALTERADA/"
        "prd-backoffice_mp-i-07fba0050e2b895ad"
    )


def test_technical_details_stay_on_one_line_without_truncation() -> None:
    now = datetime(2026, 11, 30, 19, 0, tzinfo=ZoneInfo("America/Sao_Paulo"))
    alert = Alert(
        server="mercadobitcoin-meubank-mb-prd-mp-s",
        severity=Severity("critical"),
        alertname="CHECK JAVA APPS",
        app="backoffice",
        host="host-prd",
        desc="failure",
        status_text="CRITICAL\r\nFalha detectada em:\n\nsdconta\rFim",
    )
    text = render_effective_alerts([alert], now)
    assert text.splitlines()[:4] == [
        "*Cliente:* MERCADO BITCOIN",
        "*Status:* CRITICAL",
        "*Ambiente:* PRD",
        "*Monitor:* mercadobitcoin-meubank-mb-prd-mp-s",
    ]
    assert "*Detalhes:* CRITICAL Falha detectada em:  sdconta Fim" in text
    assert all(text.splitlines())
    assert (
        "*ID do incidente:* mercadobitcoin-meubank-mb-prd-mp-s/CHECK JAVA APPS/host-prd"
        in text
    )
