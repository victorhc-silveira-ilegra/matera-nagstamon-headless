from __future__ import annotations

import re
from collections.abc import Sequence
from datetime import UTC, datetime, time, timedelta
from zoneinfo import ZoneInfo

from domain.entities.alert import Alert
from domain.services.alert_hold import (
    HOLD_CRITICAL_SECONDS,
    HOLD_FAST_SECONDS,
    HOLD_WARNING_SECONDS,
    hold_seconds,
)

STATUS_INFO_FILTER = re.compile(
    r"(?i)("
    r"Authentication problem|Connection timeout|Service unavailable|"
    r"Unknown error|Monitor URL not valid)"
)
NOISE_ALERTNAMES = frozenset({"watchdog", "infoinhibitor", "examplealert"})
LEGACY_NOISE = re.compile(
    r"(?i)(?:"
    r"(?<![a-z])debug(?![a-z])|"
    r"objetos?\s*invalidos?"
    r")"
)
KUBE_NOISE = re.compile(
    r"(?i)("
    r"kubelet|kubernetes|"
    r"(?<![a-z0-9])k8s(?![a-z0-9])|"
    r"(?<![a-z0-9])kube(?![a-z0-9])"
    r")"
)
FALCON_NOISE = re.compile(r"(?i)\bfalcon")
KUBELET_CERT_NOISE = re.compile(r"(?i)kubeletservercertificateexpiration")
KUBE_POD_CPU_NOISE = re.compile(r"(?i)altoconsumodecpu.*pod|podcpuusagehigh")
KUBE_AUXILIARY_NAMESPACES = re.compile(
    r"(?i)(?:^|/|\b)(?:[a-z0-9_-]+-(?:logging|velero)|logging|velero|kube-system|cert-manager)(?:/|\b|$)"
)
KUBE_SECONDARY_WARNINGS = re.compile(
    r"(?i)(?:replicas?\s*mismatch|deployment\s*replicas?|rollout\s*stuck|daemonset\s*rollout|job\s*not\s*completed|replicasmismatch|deploymentreplicas|rolloutstuck|daemonsetrollout|jobnotcompleted|errormessages)"
)
K8S_SRE_ALLOWED = re.compile(
    r"(?i)(?:"
    r"sloburnrate|errorbudget|burnrate|"
    r"trafficdrop|requestrate|http.*5xx|httperror|grpcerror|errorrate|"
    r"latency|responsetime|slowrequest|durationp9[59]|"
    r"ingress|servicemesh|envoy|nginx|connectionpool|activeconnection|"
    r"crashloop|livenessprobe|restarts?|oomkilled|oom|"
    r"imagepull|backoff|"
    r"targetdown|aggregatedapi|podnotready|"
    r"clusterdegraded|allreplicasdown|toomanypods|"
    r"hpa|jobfailed|cronjob|"
    r"notready|memorypressure|diskpressure|pidpressure|"
    r"throttl|overcommit|persistentvolume|pvc|failedmount|volumeattachment|"
    r"karpenter|clusterautoscaler|"
    r"etcd|coredns|kubeapi|apiserver|cert.*expir|tls.*expir|webhook|kyverno|gatekeeper"
    r")"
)
SKIP_STATES = frozenset({"suppressed", "pending", "unprocessed"})
DEFAULT_FILTER_SERVICES_REGEX = re.compile(
    r"(?i)^(podpending\s*|\s*kubecontainerwaiting)$"
)
DEFAULT_FILTER_DURATION_REGEX = re.compile(r"([4-9]|\d{2,})d", re.IGNORECASE)
MAX_DURATION_SECONDS = 345600
DURATION_UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}
DEFAULT_FILTER_TIMEZONE = ZoneInfo("America/Sao_Paulo")
DEFAULT_WINDOW_START = time(13, 30)
DEFAULT_WINDOW_END = time(18, 0)
DEFAULT_WEEKDAYS = (0, 1, 2, 3, 4)


def parse_duration_seconds(raw: str) -> int | None:
    """Interpreta uma duração de alerta e converte seu valor para segundos."""
    total = 0
    seen = False
    for token in raw.lower().replace(",", " ").split():
        if len(token) < 2:
            continue
        unit = token[-1]
        amount = token[:-1]
        if unit not in DURATION_UNITS or not amount.isdigit():
            continue
        total += int(amount) * DURATION_UNITS[unit]
        seen = True
    return total if seen else None


def _aware(instant: datetime) -> datetime:
    return instant if instant.tzinfo is not None else instant.replace(tzinfo=UTC)


def _is_kubernetes_noise(alert: Alert) -> bool:
    full_haystack = (
        f"{alert.alertname} {alert.desc} {alert.status_text} {alert.host} {alert.app}"
    )
    if KUBE_AUXILIARY_NAMESPACES.search(full_haystack) is not None:
        return True
    if alert.severity.value == "CRITICAL":
        return False
    if FALCON_NOISE.search(full_haystack) is not None:
        return True
    if KUBELET_CERT_NOISE.search(alert.alertname) is not None:
        return True
    if KUBE_POD_CPU_NOISE.search(alert.alertname) is not None:
        return True
    if KUBE_SECONDARY_WARNINGS.search(full_haystack) is not None:
        return True
    text_haystack = f"{alert.alertname} {alert.desc} {alert.status_text}"
    if K8S_SRE_ALLOWED.search(text_haystack) is not None:
        return False
    if "pod" in alert.alertname.lower():
        return True
    return KUBE_NOISE.search(text_haystack) is not None


class AlertFilterPolicy:
    """Determina os alertas aptos a aparecer em um ciclo de monitoramento."""

    def __init__(
        self,
        *,
        window_start: time = DEFAULT_WINDOW_START,
        window_end: time = DEFAULT_WINDOW_END,
        weekdays: Sequence[int] = DEFAULT_WEEKDAYS,
        timezone: ZoneInfo | None = None,
        hold_fast_seconds: int = HOLD_FAST_SECONDS,
        hold_critical_seconds: int = HOLD_CRITICAL_SECONDS,
        hold_warning_seconds: int = HOLD_WARNING_SECONDS,
        max_duration_seconds: int = MAX_DURATION_SECONDS,
        not_before: datetime | None = None,
        window_enabled: bool = True,
        allow_past_active_alerts: bool = False,
        filter_services_regex: re.Pattern[str] | None = DEFAULT_FILTER_SERVICES_REGEX,
        filter_duration_regex: re.Pattern[str] | None = DEFAULT_FILTER_DURATION_REGEX,
    ) -> None:
        self._window_start = window_start
        self._window_end = window_end
        self._weekdays = frozenset(weekdays)
        self._timezone = timezone or DEFAULT_FILTER_TIMEZONE
        self._window_enabled = window_enabled
        self._allow_past_active_alerts = allow_past_active_alerts
        self._hold_fast_seconds = hold_fast_seconds
        self._hold_critical_seconds = hold_critical_seconds
        self._hold_warning_seconds = hold_warning_seconds
        self._max_duration_seconds = max_duration_seconds
        self._not_before = not_before
        self._filter_services_regex = filter_services_regex
        self._filter_duration_regex = filter_duration_regex

    def _localize(self, instant: datetime) -> datetime:
        return _aware(instant).astimezone(self._timezone)

    def _in_daily_window(self, instant: datetime) -> bool:
        local = self._localize(instant)
        if local.weekday() not in self._weekdays:
            return False
        return self._window_start <= local.time() <= self._window_end

    def start_instant(self, alert: Alert, now: datetime) -> datetime | None:
        """Resolve o instante que serve de referência para a idade do alerta."""
        if alert.starts_at is not None:
            return _aware(alert.starts_at)
        parsed = parse_duration_seconds(alert.duration_str)
        if parsed is None:
            return None
        return _aware(now) - timedelta(seconds=parsed)

    def _starts_at_in_window_today(self, start: datetime, now: datetime) -> bool:
        local_start = self._localize(start)
        local_now = self._localize(now)
        if local_start.date() != local_now.date():
            return False
        return self._in_daily_window(start)

    def is_filtered(self, alert: Alert, now: datetime) -> bool:
        """Verifica se a ocorrência deve ser suprimida pelas regras de filtro."""
        if alert.acknowledged:
            return True
        if not alert.notifications_enabled:
            return True
        if not alert.checks_enabled:
            return True
        if alert.in_maintenance:
            return True
        if alert.is_soft_state:
            return True
        if (
            self._filter_services_regex is not None
            and self._filter_services_regex.search(alert.alertname.strip()) is not None
        ):
            return True
        if (
            self._filter_duration_regex is not None
            and alert.duration_str
            and self._filter_duration_regex.search(alert.duration_str) is not None
        ):
            return True
        status_text = alert.status_text or f"{alert.alertname} {alert.desc}"
        if STATUS_INFO_FILTER.search(status_text):
            return True
        if alert.alertname.lower() in NOISE_ALERTNAMES:
            return True
        if alert.severity.value != "CRITICAL" and LEGACY_NOISE.search(
            f"{alert.alertname} {status_text}"
        ):
            return True
        if _is_kubernetes_noise(alert):
            return True
        if alert.alert_state in SKIP_STATES:
            return True
        if alert.silenced_by or alert.inhibited_by:
            return True
        start = self.start_instant(alert, now)
        if start is None:
            return True
        if (
            not self._allow_past_active_alerts
            and not self._window_enabled
            and self._not_before is not None
            and start < _aware(self._not_before)
        ):
            return True
        needed = hold_seconds(
            alert,
            fast=self._hold_fast_seconds,
            critical=self._hold_critical_seconds,
            warning=self._hold_warning_seconds,
        )
        duration_seconds = (_aware(now) - start).total_seconds()
        if needed is None or duration_seconds < needed:
            return True
        if duration_seconds >= self._max_duration_seconds:
            return True
        if not self._window_enabled:
            return False
        if not self._allow_past_active_alerts and not self._starts_at_in_window_today(
            start, now
        ):
            return True
        return not self._in_daily_window(now)

    def apply(self, alerts: Sequence[Alert], now: datetime) -> list[Alert]:
        """Filtra a coleção de ocorrências usando as regras do ciclo."""
        return [alert for alert in alerts if not self.is_filtered(alert, now)]
