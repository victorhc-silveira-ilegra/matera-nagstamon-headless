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
        "*ALERTA DE MONITORAMENTO*\n"
        "*Status:* WARNING\n"
        "*Ambiente:* PRD\n"
        "\n"
        "*IDENTIFICAÇÃO*\n"
        "*Cliente:* coopercard-prd-mp-s\n"
        "*Serviço:* DBA  - CHECK SENHA USUARIO ORACLE ALTERADA\n"
        "*Host:* prd-backoffice_mp-i-07fba0050e2b895ad\n"
        "\n"
        "*DETALHES DO ALERTA*\n"
        "COOPERCARD matera: WARNING - Senha(s) alterada(s) recentemente: "
        "MTRAFSIG_EXTRACTOR(27/11 16:58-por:SYS) MTRAFSIG(27/11 16:58-por:SYS)\n"
        "\n"
        "*LINHA DO TEMPO*\n"
        "*Início do alarme:* 27/11/2026 - 17:11:49\n"
        "*Horário do envio:* 27/11/2026 - 17:31:59\n"
        "*Duração no Nagstamon:* 0d 0h 20m 10s\n"
        "*Fuso horário:* America/Sao_Paulo\n"
        "\n"
        "*CRITICIDADE E SLA*\n"
        "*Criticidade SLA:* Baixo (Carência: 20m)\n"
        "*Tempo decorrido (SLA):* 20m\n"
        "\n"
        "*ID do incidente:*\n"
        "coopercard-prd-mp-s/DBA  - CHECK SENHA USUARIO ORACLE ALTERADA/"
        "prd-backoffice_mp-i-07fba0050e2b895ad"
    )
