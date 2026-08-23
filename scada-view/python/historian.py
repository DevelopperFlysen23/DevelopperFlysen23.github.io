"""Historian time-series store for SCADA tag readings.

Stores tag samples in a SQLite database (standard library `sqlite3`) and
provides range queries. Each record associates a tag name, timestamp, and
floating point value.
"""

import sqlite3
import time
from contextlib import contextmanager


class Historian:
    def __init__(self, db_path="historian.db"):
        self.db_path = db_path
        self._init_schema()

    @contextmanager
    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init_schema(self):
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS samples (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tag TEXT NOT NULL,
                    ts REAL NOT NULL,
                    value REAL NOT NULL
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_samples_tag_ts "
                "ON samples(tag, ts)"
            )

    def record(self, tag, value, ts=None):
        if ts is None:
            ts = time.time()
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO samples(tag, ts, value) VALUES (?, ?, ?)",
                (tag, float(ts), float(value)),
            )

    def query_range(self, tag, start, end):
        with self._connect() as conn:
            cur = conn.execute(
                "SELECT ts, value FROM samples "
                "WHERE tag = ? AND ts >= ? AND ts <= ? ORDER BY ts",
                (tag, float(start), float(end)),
            )
            return [(row[0], row[1]) for row in cur.fetchall()]

    def latest(self, tag):
        with self._connect() as conn:
            cur = conn.execute(
                "SELECT ts, value FROM samples WHERE tag = ? "
                "ORDER BY ts DESC LIMIT 1",
                (tag,),
            )
            row = cur.fetchone()
            return (row[0], row[1]) if row else None


if __name__ == "__main__":
    hist = Historian(":memory:")
    base = time.time()
    for i in range(5):
        hist.record("tank.level", 10.0 + i, ts=base + i)
    rows = hist.query_range("tank.level", base, base + 4)
    print("queried rows:", len(rows))
    print("latest:", hist.latest("tank.level"))
