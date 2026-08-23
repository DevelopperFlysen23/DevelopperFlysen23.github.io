-- SCADA historian and alarm schema.
-- Compatible with SQLite (default) and PostgreSQL with minor type adjustments
-- (replace REAL with DOUBLE PRECISION, AUTOINCREMENT with GENERATED ALWAYS AS
-- IDENTITY where applicable).

-- Tag metadata: one row per monitored industrial point.
CREATE TABLE IF NOT EXISTS tags (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL UNIQUE,
    description TEXT,
    unit        TEXT,
    created_at  REAL NOT NULL DEFAULT (strftime('%s', 'now'))
);

-- Historian: time-series of tag samples.
CREATE TABLE IF NOT EXISTS historian (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    tag_id  INTEGER NOT NULL REFERENCES tags(id),
    ts      REAL NOT NULL,
    value   REAL NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_historian_tag_ts
    ON historian(tag_id, ts);

-- Alarm thresholds per tag.
CREATE TABLE IF NOT EXISTS thresholds (
    tag_id    INTEGER PRIMARY KEY REFERENCES tags(id),
    low       REAL,
    low_low   REAL,
    high      REAL,
    high_high REAL
);

-- Alarm event log.
CREATE TABLE IF NOT EXISTS alarms (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    tag_id    INTEGER NOT NULL REFERENCES tags(id),
    code      TEXT NOT NULL,
    severity  INTEGER NOT NULL,
    value     REAL NOT NULL,
    threshold REAL NOT NULL,
    raised_at REAL NOT NULL DEFAULT (strftime('%s', 'now')),
    cleared_at REAL
);

CREATE INDEX IF NOT EXISTS idx_alarms_tag_time
    ON alarms(tag_id, raised_at);

-- Severity lookup reference (1=LOW, 2=MEDIUM, 3=HIGH, 4=CRITICAL).
CREATE TABLE IF NOT EXISTS severities (
    level INTEGER PRIMARY KEY,
    name  TEXT NOT NULL
);

INSERT INTO severities(level, name) VALUES
    (1, 'LOW'),
    (2, 'MEDIUM'),
    (3, 'HIGH'),
    (4, 'CRITICAL');
