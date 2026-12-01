from __future__ import annotations

import json
import threading
from datetime import UTC, datetime, timedelta
from pathlib import Path

from infrastructure.adapters.file_alert_dispatch_ledger import (
    FileAlertDispatchLedger,
    _parse_at,
)

NOW = datetime(2026, 8, 13, 12, 0, 0, tzinfo=UTC)


def _ledger(tmp_path: Path, **overrides: object) -> FileAlertDispatchLedger:
    payload: dict[str, object] = {"path": tmp_path / "dispatch-ledger.json"}
    payload.update(overrides)
    return FileAlertDispatchLedger(**payload)  # type: ignore[arg-type]


def test_parse_at_rejects_invalid() -> None:
    assert _parse_at(None) is None
    assert _parse_at("") is None
    assert _parse_at("nope") is None
    assert _parse_at(NOW.isoformat()) == NOW


def test_file_ledger_claims_once_after_confirm(tmp_path: Path) -> None:
    ledger = _ledger(tmp_path)
    assert ledger.try_claim(fingerprint="abc", now=NOW, window_minutes=30) is True
    assert ledger.try_claim(fingerprint="abc", now=NOW, window_minutes=30) is False
    ledger.confirm(fingerprint="abc", now=NOW)
    assert (
        ledger.try_claim(
            fingerprint="abc", now=NOW + timedelta(minutes=29), window_minutes=30
        )
        is False
    )
    assert (
        ledger.try_claim(
            fingerprint="abc", now=NOW + timedelta(minutes=30), window_minutes=30
        )
        is False
    )
    assert (
        ledger.try_claim(
            fingerprint="abc", now=NOW + timedelta(days=2), window_minutes=30
        )
        is False
    )


def test_file_ledger_release_allows_reclaim(tmp_path: Path) -> None:
    ledger = _ledger(tmp_path)
    assert ledger.try_claim(fingerprint="abc", now=NOW, window_minutes=30) is True
    ledger.release(fingerprint="abc")
    assert ledger.try_claim(fingerprint="abc", now=NOW, window_minutes=30) is True


def test_file_ledger_release_unknown_is_noop(tmp_path: Path) -> None:
    _ledger(tmp_path).release(fingerprint="missing")


def test_file_ledger_pending_ttl_allows_reclaim(tmp_path: Path) -> None:
    ledger = _ledger(tmp_path, pending_ttl_seconds=120)
    assert ledger.try_claim(fingerprint="abc", now=NOW, window_minutes=30) is True
    assert (
        ledger.try_claim(
            fingerprint="abc", now=NOW + timedelta(seconds=120), window_minutes=30
        )
        is True
    )


def test_file_ledger_confirm_without_pending(tmp_path: Path) -> None:
    ledger = _ledger(tmp_path)
    ledger.confirm(fingerprint="abc", now=NOW)
    assert ledger.try_claim(fingerprint="abc", now=NOW, window_minutes=30) is False


def test_file_ledger_corrupt_json_starts_empty(tmp_path: Path) -> None:
    path = tmp_path / "dispatch-ledger.json"
    path.write_text("{not-json", encoding="utf-8")
    ledger = FileAlertDispatchLedger(path)
    assert ledger.try_claim(fingerprint="abc", now=NOW, window_minutes=30) is True


def test_file_ledger_rejects_non_object_payload(tmp_path: Path) -> None:
    path = tmp_path / "dispatch-ledger.json"
    path.write_text("[]", encoding="utf-8")
    ledger = FileAlertDispatchLedger(path)
    assert ledger.try_claim(fingerprint="abc", now=NOW, window_minutes=30) is True


def test_file_ledger_skips_invalid_records(tmp_path: Path) -> None:
    path = tmp_path / "dispatch-ledger.json"
    path.write_text(
        json.dumps(
            {
                "bad-status": {"status": "other", "at": NOW.isoformat()},
                "bad-at": {"status": "sent", "at": "nope"},
                "not-record": "x",
            }
        ),
        encoding="utf-8",
    )
    ledger = FileAlertDispatchLedger(path)
    assert ledger.try_claim(fingerprint="bad-at", now=NOW, window_minutes=30) is True
    assert ledger.try_claim(fingerprint="ok", now=NOW, window_minutes=30) is True


def test_file_ledger_binary_file_starts_empty(tmp_path: Path) -> None:
    path = tmp_path / "dispatch-ledger.json"
    path.write_bytes(b"\xff\xfe")
    ledger = FileAlertDispatchLedger(path)
    assert ledger.try_claim(fingerprint="abc", now=NOW, window_minutes=30) is True


def test_file_ledger_thread_race_only_one_wins(tmp_path: Path) -> None:
    ledger = _ledger(tmp_path)
    results: list[bool] = []
    barrier = threading.Barrier(8)

    def _claim() -> None:
        barrier.wait()
        results.append(ledger.try_claim(fingerprint="same", now=NOW, window_minutes=30))

    threads = [threading.Thread(target=_claim) for _ in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert results.count(True) == 1
    assert results.count(False) == 7


def test_file_ledger_reconcile_active_expires_resolved_after_window(
    tmp_path: Path,
) -> None:
    path = tmp_path / "dispatch-ledger.json"
    ledger = FileAlertDispatchLedger(path, pending_ttl_seconds=120)
    assert ledger.try_claim(fingerprint="active", now=NOW, window_minutes=30) is True
    ledger.confirm(fingerprint="active", now=NOW)
    assert ledger.try_claim(fingerprint="resolved", now=NOW, window_minutes=30) is True
    ledger.confirm(fingerprint="resolved", now=NOW)
    assert (
        ledger.try_claim(fingerprint="stale_pending", now=NOW, window_minutes=30)
        is True
    )
    records = json.loads(path.read_text(encoding="utf-8"))
    records["bad_at"] = {"status": "sent", "at": "invalid"}
    path.write_text(json.dumps(records), encoding="utf-8")

    within_window = NOW + timedelta(minutes=15)
    ledger.reconcile_active(
        active_fingerprints=frozenset({"active"}),
        now=within_window,
        window_minutes=30,
    )
    assert (
        ledger.try_claim(fingerprint="resolved", now=within_window, window_minutes=30)
        is False
    )

    after_window = NOW + timedelta(minutes=30)
    ledger.reconcile_active(
        active_fingerprints=frozenset({"active"}),
        now=after_window,
        window_minutes=30,
    )
    assert (
        ledger.try_claim(fingerprint="active", now=after_window, window_minutes=30)
        is False
    )
    assert (
        ledger.try_claim(fingerprint="resolved", now=after_window, window_minutes=30)
        is True
    )
    assert (
        ledger.try_claim(
            fingerprint="stale_pending", now=after_window, window_minutes=30
        )
        is True
    )


def test_file_ledger_resolved_alerts_transition_and_meta(tmp_path: Path) -> None:
    ledger = _ledger(tmp_path)
    ledger.try_claim(fingerprint="f1", now=NOW, window_minutes=30)
    meta = {"server": "core", "target": "workload-a", "incident_id": "core/a"}
    ledger.confirm(fingerprint="f1", now=NOW, meta=meta)

    next_cycle = NOW + timedelta(minutes=5)
    resolved = ledger.reconcile_active(
        active_fingerprints=frozenset(),
        now=next_cycle,
        window_minutes=30,
        polled_servers=frozenset({"other_server"}),
    )
    assert resolved == []

    resolved = ledger.reconcile_active(
        active_fingerprints=frozenset(),
        now=next_cycle,
        window_minutes=30,
        polled_servers=frozenset({"core"}),
    )
    assert len(resolved) == 1
    assert resolved[0]["server"] == "core"
    assert resolved[0]["target"] == "workload-a"
    assert resolved[0]["incident_id"] == "core/a"
    assert resolved[0]["sent_at"] == NOW.isoformat()
    assert resolved[0]["resolved_at"] == next_cycle.isoformat()

    subsequent = ledger.reconcile_active(
        active_fingerprints=frozenset(),
        now=next_cycle + timedelta(minutes=1),
        window_minutes=30,
        polled_servers=frozenset({"core"}),
    )
    assert subsequent == []


def test_file_ledger_reclaims_sent_entry_when_new_incident_started_later(
    tmp_path: Path,
) -> None:
    ledger = _ledger(tmp_path)
    assert ledger.try_claim(fingerprint="f1", now=NOW, window_minutes=30) is True
    ledger.confirm(fingerprint="f1", now=NOW)
    later = NOW + timedelta(days=5)
    assert (
        ledger.try_claim(
            fingerprint="f1",
            now=later,
            window_minutes=30,
            started_at=NOW + timedelta(seconds=30),
        )
        is False
    )
    assert (
        ledger.try_claim(
            fingerprint="f1",
            now=later,
            window_minutes=30,
            started_at=later - timedelta(minutes=10),
        )
        is True
    )
