from __future__ import annotations

import io
import json
from datetime import UTC, datetime, timedelta

import httpx
import pytest

from domain.entities.alert import Alert
from domain.entities.severity import Severity
from infrastructure.adapters.composite_alert_sink import CompositeAlertSink
from infrastructure.adapters.google_chat_http import GoogleChatWebhookSink
from infrastructure.adapters.stdout_alert_sink import StdoutAlertSink


@pytest.mark.parametrize(
    ("server", "client"),
    [
        ("mercadobitcoin-meubank-mb-prd-mp-s", "MERCADO BITCOIN"),
        ("alertmanager-coopercard-newp-prd", "COOPERCARD"),
        ("cliente-novo-prd", "CLIENTE-NOVO-PRD"),
    ],
)
def test_client_first_and_compact_alert_are_identical_in_both_channels(
    server: str, client: str
) -> None:
    now = datetime(2026, 11, 30, 19, 0, tzinfo=UTC)
    alert = Alert(
        server=server,
        severity=Severity("critical"),
        alertname="CHECK JAVA APPS",
        host="host-prd",
        app="backoffice",
        desc="Falha detectada em: sdconta",
        starts_at=now - timedelta(minutes=16),
    )
    messages: list[str] = []

    def respond(request: httpx.Request) -> httpx.Response:
        messages.append(json.loads(request.content)["text"])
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
    original_key = alert.dedup_key()
    sink.publish([alert], fetched_at=now)
    assert len(messages) == 1
    text = messages[0]
    assert text.splitlines()[:4] == [
        f"*Cliente:* {client}",
        "*Status:* CRITICAL",
        "*Ambiente:* PRD",
        f"*Monitor:* {server}",
    ]
    assert "\n\n" not in text
    assert f"*ID do incidente:* {server}/CHECK JAVA APPS/host-prd" in text
    assert alert.dedup_key() == original_key
    assert alert.server == server
    assert stdout.getvalue() == f"\n{text}\n\n"
