from __future__ import annotations

import io
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import Mock

import httpx
import pytest

from application.ports.clock import ClockPort
from application.ports.monitor_client import MonitorClientPort
from application.ports.server_config import ServerConfigPort
from application.use_cases.poll_monitors import PollMonitorsUseCase
from domain.entities.alert import Alert
from domain.entities.monitor_server import MonitorServer
from domain.entities.severity import Severity
from domain.services.alert_filter import AlertFilterPolicy
from infrastructure.adapters.composite_alert_sink import CompositeAlertSink
from infrastructure.adapters.file_alert_dispatch_ledger import FileAlertDispatchLedger
from infrastructure.adapters.google_chat_http import GoogleChatWebhookSink
from infrastructure.adapters.stdout_alert_sink import StdoutAlertSink


@pytest.mark.parametrize(
    ("server", "environment"),
    [
        ("travelex-hml-mp-s", "HML"),
        ("alertmanager-travelex-mip", "PRD"),
    ],
)
def test_grouped_incident_heartbeat_and_resolution_share_compact_bold_format(
    tmp_path: Path, server: str, environment: str
) -> None:
    now = datetime(2026, 11, 30, 19, 11, 2, tzinfo=UTC)
    alerts = [
        Alert(
            server=server,
            severity=Severity("critical"),
            alertname=f"DiskFull_{index}",
            app="backoffice",
            host="host-hml",
            desc="disk full",
            environment=environment,
            starts_at=now - timedelta(minutes=25),
        )
        for index in range(5)
    ]
    payloads: list[dict[str, object]] = []

    def respond(request: httpx.Request) -> httpx.Response:
        payloads.append(json.loads(request.content))
        return httpx.Response(200, json={"name": "spaces/AAA/messages/confirmed"})

    stdout = io.StringIO()
    sink = CompositeAlertSink(
        StdoutAlertSink(stream=stdout),
        GoogleChatWebhookSink(
            "https://chat.googleapis.com/v1/spaces/AAA/messages?key=test&token=test",
            timeout_seconds=1,
            transport=httpx.MockTransport(respond),
        ),
    )
    config = Mock(spec=ServerConfigPort)
    config.list_enabled.return_value = [
        MonitorServer(server, "http://monitor.example", "", "", "", "nagios")
    ]
    monitor = Mock(spec=MonitorClientPort)
    monitor.fetch_all.side_effect = [alerts, []]
    clock = Mock(spec=ClockPort)
    clock.now.side_effect = [now, now + timedelta(minutes=1)]
    use_case = PollMonitorsUseCase(
        config,
        monitor,
        sink,
        clock,
        filter_policy=AlertFilterPolicy(),
        dispatch_ledger=FileAlertDispatchLedger(tmp_path / "ledger.json"),
    )
    assert use_case.execute().claimed_count == 1
    assert use_case.execute().claimed_count == 0
    assert len(payloads) == 3
    messages = [str(payload["text"]) for payload in payloads]
    assert "*Detalhes:* Detectados 5 alertas simultâneos" in messages[0]
    assert messages[1].startswith("*Status:* MONITORAMENTO EM EXECUÇÃO\n")
    assert messages[2].startswith(
        f"*Cliente:* TRAVELEX\n*Status:* RESOLVIDO\n*Ambiente:* {environment}\n"
    )
    assert "*Tempo desde o envio do alerta:* 1 minuto\n" in messages[2]
    assert "\0" not in messages[2]
    original_id = next(
        line
        for line in messages[0].splitlines()
        if line.startswith("*ID do incidente:*")
    )
    assert original_id in messages[2].splitlines()
    assert payloads[0]["thread"] == payloads[2]["thread"]
    assert "thread" not in payloads[1]
    for message in messages:
        assert "\n\n" not in message
        assert all(
            line.startswith("*") and ":* " in line for line in message.splitlines()
        )
    assert stdout.getvalue() == "".join(f"\n{message}\n\n" for message in messages)
