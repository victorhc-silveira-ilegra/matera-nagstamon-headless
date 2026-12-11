from __future__ import annotations

import logging
import re
from datetime import datetime
from html.parser import HTMLParser
from urllib.parse import unquote

import httpx

from domain.entities.alert import Alert
from domain.entities.monitor_server import MonitorServer
from domain.entities.severity import Severity
from infrastructure.adapters.http_client import build_http_client, log_fetch_failed
from infrastructure.adapters.monitor_circuit_breaker import MonitorCircuitBreaker

CGI_SUFFIX = "/cgi-bin/status.cgi?host=all&servicestatustypes=253&limit=0"
DURATION_RE = re.compile(r"(\d+d\s+\d+h\s+\d+m(?:\s+\d+s)?)", re.IGNORECASE)
STATUS_CLASS_RE = re.compile(r"^status(CRITICAL|WARNING)(ACK)?$", re.IGNORECASE)


def _query_param(html: str, name: str) -> str:
    match = re.search(rf"{re.escape(name)}=([^&\"'\s>]+)", html, re.IGNORECASE)
    if not match:
        return ""
    return unquote(match.group(1).replace("+", " ")).strip()


def _severity_from_class(classes: str) -> tuple[str | None, bool]:
    found: str | None = None
    ack = False
    for token in classes.split():
        match = STATUS_CLASS_RE.match(token)
        if match:
            found = match.group(1).upper()
            ack = match.group(2) is not None
    return found, ack


class _Td:
    def __init__(self, classes: str) -> None:
        self.classes = classes
        self.parts: list[str] = []
        self.hrefs: list[str] = []

    @property
    def text(self) -> str:
        return " ".join(part.strip() for part in self.parts if part.strip())


class _NagiosHtmlParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.rows: list[list[_Td]] = []
        self._tr_stack: list[list[_Td]] = []
        self._td_stack: list[_Td] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        mapping = {key: (value or "") for key, value in attrs}
        if tag == "tr":
            self._tr_stack.append([])
        elif tag == "td" and self._tr_stack:
            self._td_stack.append(_Td(mapping.get("class", "")))
        elif tag == "a" and self._td_stack:
            href = mapping.get("href", "")
            if href:
                for cell in self._td_stack:
                    cell.hrefs.append(href)
        elif tag == "img" and self._td_stack:
            alt = mapping.get("alt") or mapping.get("title") or ""
            src = mapping.get("src") or ""
            for cell in self._td_stack:
                if alt:
                    cell.parts.append(alt)
                if src:
                    cell.parts.append(src)

    def handle_endtag(self, tag: str) -> None:
        if tag == "td" and self._td_stack:
            cell = self._td_stack.pop()
            if self._tr_stack:
                self._tr_stack[-1].append(cell)
        elif tag == "tr" and self._tr_stack:
            row = self._tr_stack.pop()
            if row:
                self.rows.append(row)

    def handle_data(self, data: str) -> None:
        for cell in self._td_stack:
            cell.parts.append(data)


def _alerts_from_html(server: MonitorServer, html: str) -> list[Alert]:
    parser = _NagiosHtmlParser()
    parser.feed(html)
    parser.close()
    alerts: list[Alert] = []
    last_host = ""
    last_host_ack = False
    last_host_in_maintenance = False
    last_host_notifications_disabled = False
    last_host_checks_disabled = False
    last_host_down_or_unreachable = False
    for row in parser.rows:
        severity: str | None = None
        ack = False
        for cell in row:
            sev, cell_ack = _severity_from_class(cell.classes)
            if sev is not None:
                severity = sev
                ack = ack or cell_ack
        if severity is None:
            continue
        blob = " ".join(cell.text for cell in row)
        href_blob = " ".join(href for cell in row for href in cell.hrefs)
        host = _query_param(href_blob, "host")
        if not host and row and _severity_from_class(row[0].classes)[0] is None:
            host = row[0].text
        if not host:
            host = last_host
        if host and host != last_host:
            last_host = host
            host_cell = (
                row[0]
                if (
                    row
                    and (
                        row[0].text.strip() == host
                        or any(
                            "type=1" in h or f"host={host}" in h for h in row[0].hrefs
                        )
                    )
                )
                else None
            )
            if host_cell is not None:
                h_text = f"{host_cell.text} {' '.join(host_cell.hrefs)}".upper()
                h_classes = host_cell.classes.upper()
                last_host_ack = "ACKNOWLEDGED" in h_text or "ack.gif" in h_text.lower()
                last_host_in_maintenance = (
                    "DOWNTIME" in h_text or "downtime" in h_text.lower()
                )
                last_host_notifications_disabled = (
                    "NOTIFICATIONS DISABLED" in h_text or "nd.gif" in h_text.lower()
                )
                last_host_checks_disabled = (
                    "CHECKS DISABLED" in h_text or "cd.gif" in h_text.lower()
                )
                last_host_down_or_unreachable = (
                    "STATUSHOSTDOWN" in h_classes
                    or "STATUSHOSTUNREACHABLE" in h_classes
                    or "down.gif" in h_text.lower()
                    or "unreachable.gif" in h_text.lower()
                )
            else:
                last_host_ack = False
                last_host_in_maintenance = False
                last_host_notifications_disabled = False
                last_host_checks_disabled = False
                last_host_down_or_unreachable = False
        if last_host_down_or_unreachable:
            continue
        service = _query_param(href_blob, "service")
        if not service and len(row) > 1:
            service = row[1].text
        duration = ""
        if len(row) >= 5:
            match = DURATION_RE.search(row[4].text)
            if match:
                duration = match.group(1)
        if not duration:
            match = DURATION_RE.search(blob)
            duration = match.group(1) if match else ""
        info = row[-1].text if row else ""
        full_text = f"{blob} {href_blob}".upper()
        if "ACKNOWLEDGED" in full_text or last_host_ack:
            ack = True
        in_maintenance = (
            "DOWNTIME" in full_text
            or "downtime" in href_blob.lower()
            or last_host_in_maintenance
        )
        notifications_enabled = not (
            "NOTIFICATIONS DISABLED" in full_text
            or "nd.gif" in f"{blob} {href_blob}".lower()
            or last_host_notifications_disabled
        )
        checks_enabled = not (
            "CHECKS DISABLED" in full_text
            or "cd.gif" in f"{blob} {href_blob}".lower()
            or last_host_checks_disabled
        )
        is_soft_state = "SOFT" in full_text
        if not is_soft_state:
            attempt_match = re.search(r"\b(\d+)\s*/\s*(\d+)\b", blob)
            if attempt_match:
                cur, total = int(attempt_match.group(1)), int(attempt_match.group(2))
                if 0 < cur < total:
                    is_soft_state = True
        alertname = service or "NagiosAlert"
        app = host or "N/A"
        alerts.append(
            Alert(
                server=server.name,
                severity=Severity(severity),
                alertname=alertname,
                app=app,
                desc=(info[:120] if info else alertname),
                status_text=info,
                duration_str=duration,
                acknowledged=ack,
                host=host,
                notifications_enabled=notifications_enabled,
                in_maintenance=in_maintenance,
                is_soft_state=is_soft_state,
                checks_enabled=checks_enabled,
            )
        )
    return alerts


class NagiosCgiHttpClient:
    """Consulta Nagios CGI e normaliza as ocorrências retornadas."""

    def __init__(
        self,
        timeout_seconds: float,
        transport: httpx.BaseTransport | None = None,
        circuit_breaker: MonitorCircuitBreaker | None = None,
    ) -> None:
        self._timeout_seconds = timeout_seconds
        self._transport = transport
        self._circuit_breaker = circuit_breaker

    def fetch(self, server: MonitorServer) -> list[Alert]:
        """Consulta o servidor fornecido e converte a resposta em ocorrências."""
        url = f"{server.url.rstrip('/')}{CGI_SUFFIX}"
        client = build_http_client(server, self._timeout_seconds, self._transport)
        now_dt = datetime.now().astimezone()
        try:
            response = client.get(url)
            if response.status_code != 200:
                if self._circuit_breaker is not None:
                    self._circuit_breaker.record_failure(server.name, now_dt)
                log_fetch_failed(
                    server,
                    error_type="http_status",
                    http_status=response.status_code,
                    exc_info=logging.getLogger(__name__).isEnabledFor(logging.DEBUG),
                )
                return []
            if self._circuit_breaker is not None:
                self._circuit_breaker.record_success(server.name)
            return _alerts_from_html(server, response.text)
        except httpx.HTTPError as exc:
            if self._circuit_breaker is not None:
                self._circuit_breaker.record_failure(server.name, now_dt)
            log_fetch_failed(
                server,
                error_type=type(exc).__name__,
                exc_info=logging.getLogger(__name__).isEnabledFor(logging.DEBUG),
            )
            return []
        finally:
            client.close()
