"""Tiny SQLite-backed watch-list storage.

Schema:
  watches      — what marks the customer is monitoring
  alerts       — historical hits we've surfaced (so we don't re-alert)
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

DB_DEFAULT = Path.home() / ".tmwatch" / "tmwatch.sqlite"


SCHEMA = """
CREATE TABLE IF NOT EXISTS watches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mark TEXT NOT NULL,
    classes TEXT,
    threshold REAL NOT NULL DEFAULT 0.75,
    notify_email TEXT,
    created_at TEXT NOT NULL,
    UNIQUE(mark, classes)
);

CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    watch_id INTEGER NOT NULL,
    serial_number TEXT NOT NULL,
    candidate_mark TEXT NOT NULL,
    score REAL NOT NULL,
    notes TEXT,
    seen_at TEXT NOT NULL,
    FOREIGN KEY (watch_id) REFERENCES watches(id),
    UNIQUE(watch_id, serial_number)
);
"""


@contextmanager
def connect(path: Path | str | None = None) -> Iterator[sqlite3.Connection]:
    p = Path(path) if path else DB_DEFAULT
    p.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(p)
    conn.row_factory = sqlite3.Row
    try:
        conn.executescript(SCHEMA)
        yield conn
        conn.commit()
    finally:
        conn.close()


def add_watch(mark: str, *, classes: list[str] | None = None, threshold: float = 0.75, notify_email: str | None = None, db: Path | None = None) -> int:
    classes_str = ",".join(classes) if classes else None
    now = datetime.now(timezone.utc).isoformat()
    with connect(db) as c:
        cur = c.execute(
            "INSERT OR IGNORE INTO watches (mark, classes, threshold, notify_email, created_at) VALUES (?, ?, ?, ?, ?)",
            (mark, classes_str, threshold, notify_email, now),
        )
        if cur.lastrowid:
            return cur.lastrowid
        # Already existed — fetch id
        row = c.execute("SELECT id FROM watches WHERE mark = ? AND COALESCE(classes,'') = COALESCE(?,'')", (mark, classes_str)).fetchone()
        return row["id"]


def list_watches(db: Path | None = None) -> list[dict]:
    with connect(db) as c:
        return [dict(r) for r in c.execute("SELECT * FROM watches ORDER BY id")]


def remove_watch(watch_id: int, db: Path | None = None) -> bool:
    with connect(db) as c:
        cur = c.execute("DELETE FROM watches WHERE id = ?", (watch_id,))
        return cur.rowcount > 0


def record_alert(watch_id: int, serial_number: str, candidate_mark: str, score: float, notes: str = "", db: Path | None = None) -> bool:
    """Returns True if this is a NEW alert; False if we'd already alerted."""
    now = datetime.now(timezone.utc).isoformat()
    with connect(db) as c:
        try:
            c.execute(
                "INSERT INTO alerts (watch_id, serial_number, candidate_mark, score, notes, seen_at) VALUES (?, ?, ?, ?, ?, ?)",
                (watch_id, serial_number, candidate_mark, score, notes, now),
            )
            return True
        except sqlite3.IntegrityError:
            return False


def list_alerts(*, watch_id: int | None = None, since: str | None = None, db: Path | None = None) -> list[dict]:
    sql = "SELECT a.*, w.mark AS watched_mark FROM alerts a JOIN watches w ON w.id = a.watch_id"
    args: list = []
    where = []
    if watch_id is not None:
        where.append("a.watch_id = ?")
        args.append(watch_id)
    if since:
        where.append("a.seen_at >= ?")
        args.append(since)
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY a.seen_at DESC"
    with connect(db) as c:
        return [dict(r) for r in c.execute(sql, args)]
