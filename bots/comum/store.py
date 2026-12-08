"""SQLite local de um bot: ações de moderação, registro e marcas. Nunca guarda texto de mensagens de membros."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Optional

SCHEMA = """
CREATE TABLE IF NOT EXISTS actions (
    id INTEGER PRIMARY KEY, kind TEXT NOT NULL, target INTEGER NOT NULL, proposer INTEGER NOT NULL,
    reason TEXT NOT NULL, data TEXT NOT NULL DEFAULT '{}', state TEXT NOT NULL DEFAULT 'pending',
    created REAL NOT NULL, expires REAL NOT NULL, decider INTEGER, decided REAL, detail TEXT, message_id INTEGER
);
CREATE TABLE IF NOT EXISTS audit (
    id INTEGER PRIMARY KEY, ts REAL NOT NULL, actor INTEGER NOT NULL, event TEXT NOT NULL,
    action_id INTEGER, result TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS marks (key TEXT PRIMARY KEY, value TEXT NOT NULL);
"""


def connect(path) -> sqlite3.Connection:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    db.commit()
    return db


def audit(db: sqlite3.Connection, *, now: float, actor: int, event: str, result: str,
          action_id: Optional[int] = None) -> None:
    db.execute("INSERT INTO audit (ts, actor, event, action_id, result) VALUES (?,?,?,?,?)",
               (now, actor, event, action_id, result))
    db.commit()


def get_mark(db: sqlite3.Connection, key: str) -> Optional[str]:
    row = db.execute("SELECT value FROM marks WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else None


def set_mark(db: sqlite3.Connection, key: str, value: str) -> None:
    db.execute("INSERT INTO marks (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
               (key, value))
    db.commit()
