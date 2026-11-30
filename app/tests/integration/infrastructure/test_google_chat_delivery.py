from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import Mock

import httpx

from application.ports.clock import ClockPort
from application.ports.monitor_client import MonitorClientPort
from application.ports.server_config import ServerConfigPort
from application.use_cases.poll_monitors import PollMonitorsUseCase
from domain.entities.alert import Alert
from domain.entities.severity import Severity
from domain.services.alert_filter import AlertFilterPolicy
from infrastructure.adapters.file_alert_dispatch_ledger import FileAlertDispatchLedger
from infrastructure.adapters.google_chat_http import GoogleChatWebhookSink


def test_unconfirmed_delivery_retries_before_persisting_success(tmp_path: Path) -> None:
    now = datetime(2026, 11, 30, 18, 0, tzinfo=UTC)
    alert = Alert(
        server="core",
        severity=Severity("critical"),
        alertname="DiskFull",
        app="db01",
        desc="disk full",
        starts_at=now - timedelta(hours=1),
    )
    responses = iter(
        [
            httpx.Response(200, text="<html>gateway</html>"),
            httpx.Response(200, json={"name": "spaces/AAA/messages/confirmed"}),
        ]
    )
    sink = GoogleChatWebhookSink(
        "https://chat.googleapis.com/v1/spaces/AAA/messages?key=test&token=test",
        timeout_seconds=1,
        transport=httpx.MockTransport(lambda request: next(responses)),
    )
    config = Mock(spec=ServerConfigPort)
    config.list_enabled.return_value = []
    monitor = Mock(spec=MonitorClientPort)
    monitor.fetch_all.return_value = [alert]
    clock = Mock(spec=ClockPort)
    clock.now.return_value = now
    ledger_path = tmp_path / "ledger.json"

    def use_case() -> PollMonitorsUseCase:
        return PollMonitorsUseCase(
            config,
            monitor,
            sink,
            clock,
            filter_policy=AlertFilterPolicy(window_enabled=False),
            dispatch_ledger=FileAlertDispatchLedger(ledger_path),
            heartbeat_enabled=False,
        )

    failed = use_case().execute()
    assert failed.alerts_count == 1
    assert failed.claimed_count == 0
    retried = use_case().execute()
    assert retried.claimed_count == 1
    assert retried.skipped_duplicate_count == 0
    confirmed = use_case().execute()
    assert confirmed.claimed_count == 0
    assert confirmed.skipped_duplicate_count == 1
