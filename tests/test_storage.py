"""Storage tests. Uses tempfile DB; no shared state."""

from __future__ import annotations

import tempfile
from pathlib import Path

from src import storage


def _tmpdb() -> Path:
    return Path(tempfile.mkdtemp()) / "test.sqlite"


def test_add_and_list_watch():
    db = _tmpdb()
    wid = storage.add_watch("Acme", classes=["009"], threshold=0.8, db=db)
    assert wid > 0

    rows = storage.list_watches(db=db)
    assert len(rows) == 1
    assert rows[0]["mark"] == "Acme"
    assert rows[0]["classes"] == "009"
    assert rows[0]["threshold"] == 0.8


def test_add_watch_idempotent():
    db = _tmpdb()
    a = storage.add_watch("Acme", classes=["009"], db=db)
    b = storage.add_watch("Acme", classes=["009"], db=db)
    assert a == b


def test_record_alert_dedupes():
    db = _tmpdb()
    wid = storage.add_watch("Acme", db=db)
    assert storage.record_alert(wid, "12345", "Acmee", 0.9, "look-alike", db=db) is True
    assert storage.record_alert(wid, "12345", "Acmee", 0.9, "look-alike", db=db) is False


def test_list_alerts_includes_watched_mark():
    db = _tmpdb()
    wid = storage.add_watch("Acme", db=db)
    storage.record_alert(wid, "12345", "Acmee", 0.9, db=db)
    alerts = storage.list_alerts(db=db)
    assert len(alerts) == 1
    assert alerts[0]["watched_mark"] == "Acme"
    assert alerts[0]["candidate_mark"] == "Acmee"


def test_remove_watch():
    db = _tmpdb()
    wid = storage.add_watch("Acme", db=db)
    assert storage.remove_watch(wid, db=db) is True
    assert storage.list_watches(db=db) == []
