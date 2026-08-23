# scada-view

Industrial control-room HMI backend. The frontend (`index.html`, `css/`,
`js/`) renders live process graphics while the backend modules below supply
data acquisition, storage, and alarm logic.

## Data flow

1. **Acquisition** — `python/modbus.py` polls field devices over Modbus TCP
   and reads holding registers.
2. **Historian** — `python/historian.py` persists each tag sample into a
   SQLite time-series store and supports range queries.
3. **Alarming** — `python/alarms.py` evaluates configured thresholds and
   routes alarms by severity to console and (optionally) email.

## Modules

### Python (`python/`)

- `modbus.py` — `ModbusTcpClient`, a standard-library Modbus TCP client that
  builds and parses MBAP/PDU frames for holding-register reads (ports 502).
- `historian.py` — `Historian` class storing `(tag, ts, value)` samples in
  SQLite with indexed range queries.
- `alarms.py` — `AlarmManager` evaluating low/low-low/high/high-high limits,
  emitting `Alarm` objects and routing via pluggable handlers.
- `requirements.txt` — `pymodbus` (optional; the bundled client is
  dependency-free). `sqlite3` is standard library.

### C (`c/`)

- `driver.c` — PLC driver stub: connects to a TCP socket, reads/writes
  holding registers. Standard library only.

### SQL (`sql/`)

- `schema.sql` — SQLite/PostgreSQL schema for `tags`, `historian`,
  `thresholds`, `alarms`, and `severities`.

## Running

Python:

```
cd python
pip install -r requirements.txt
python modbus.py
python historian.py
python alarms.py
```

C (Linux/macOS):

```
gcc -O2 -std=c11 c/driver.c -o driver
./driver
```

Database setup:

```
sqlite3 scada.db < sql/schema.sql
```

## License

MIT — see `LICENSE`.
