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
from application.use_cases.poll_monitors import PollMonitorsUseCase, fingerprint_for
from domain.entities.alert import Alert
from domain.entities.monitor_server import MonitorServer
from domain.entities.severity import Severity
from domain.services.alert_filter import AlertFilterPolicy
from infrastructure.adapters.composite_alert_sink import CompositeAlertSink
from infrastructure.adapters.file_alert_dispatch_ledger import FileAlertDispatchLedger
from infrastructure.adapters.google_chat_http import GoogleChatWebhookSink
from infrastructure.adapters.stdout_alert_sink import StdoutAlertSink


@pytest.mark.parametrize(
    ("scenario", "published_count"),
    [("new", 1), ("duplicate", 0), ("failure", 0), ("dedup_disabled", 1)],
)
def test_heartbeat_reports_real_delivery_counts_with_sink_parity(
    tmp_path: Path, scenario: str, published_count: int
) -> None:
    now = datetime(2026, 11, 30, 18, 0, tzinfo=UTC)
    alert = Alert(
        server="core",
        severity=Severity("critical"),
        alertname="DiskFull",
        app="db01",
        desc="disk full",
        starts_at=now - timedelta(minutes=30),
    )
    messages: list[str] = []

    def respond(request: httpx.Request) -> httpx.Response:
        text = json.loads(request.content)["text"]
        messages.append(text)
        status = 503 if scenario == "failure" and "*Cliente:*" in text else 200
        return httpx.Response(status, json={"name": "spaces/AAA/messages/confirmed"})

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
        MonitorServer("core", "http://monitor.example", "", "", "", "nagios")
    ]
    monitor = Mock(spec=MonitorClientPort)
    monitor.fetch_all.return_value = [alert]
    clock = Mock(spec=ClockPort)
    clock.now.return_value = now
    ledger = FileAlertDispatchLedger(tmp_path / "ledger.json")
    if scenario == "duplicate":
        fingerprint = fingerprint_for(alert)
        ledger.try_claim(fingerprint=fingerprint, now=now, window_minutes=240)
        ledger.confirm(fingerprint=fingerprint, now=now)
    result = PollMonitorsUseCase(
        config,
        monitor,
        sink,
        clock,
        filter_policy=AlertFilterPolicy(),
        dispatch_ledger=None if scenario == "dedup_disabled" else ledger,
    ).execute()
    heartbeat = messages[-1]
    assert heartbeat.startswith("*Status:* MONITORAMENTO EM EXECUÇÃO\n")
    assert "*Monitores configurados:* 1" in heartbeat
    assert "*Alertas elegíveis:* 1" in heartbeat
    assert "*Clientes com alertas:* CORE" in heartbeat
    assert not any(line.startswith("*Alerta ") for line in heartbeat.splitlines())
    assert f"*Alertas enviados neste ciclo:* {published_count}" in heartbeat
    assert result.claimed_count == published_count
    assert stdout.getvalue().endswith(f"\n{heartbeat}\n\n")
    assert all(text in stdout.getvalue() for text in messages)
