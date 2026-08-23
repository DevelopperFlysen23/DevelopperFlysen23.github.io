# Virtual PLC — IEC 61131-3 Ladder Logic Runtime & Connected Factory

A fully software-based **PLC (Programmable Logic Controller)** platform: a
ladder-logic runtime executing a real bottling-line program, an animated
factory-floor simulator, and a web HMI that monitors and commands the PLC
over MQTT — the same class of tooling used in industrial automation.

```
+--------------------+  100 Hz scan   +----------------------+   MQTT 10 Hz  +----------------------+
| Ladder program     | ------------>  | Factory floor        | ------------> | Web HMI (SCADA)      |
| (IEC 61131-3 engine)|  inputs+outputs| (conveyor, pushers,  | tag table     | (tag table, rung     |
+--------------------+                | sensors, chutes)     |               | state, counters,     |
        |                             +----------------------+               | start/stop/jam)      |
        | ladder HMI (pygame): live rung diagram, coils, timers, counters     +----------------------+
```

## Features

- **Ladder Logic runtime** (`ladder.py`) — IEC 61131-3-inspired instructions:
  `XIC`/`XIO` contacts, `OTE`/`OTL`/`OTU` coils, parallel branches, **TON**
  timers, **CTU** counters and counter reset. Executed in a true **scan
  cycle** (read inputs → evaluate rungs → write outputs) at 100 Hz, with
  live scan-time and cycle-count diagnostics.
- **Real application program** (`program.py`) — the actual PLC program for a
  bottling & sorting line: seal-in start/stop with E-STOP, vision-based
  classification latches, two pneumatic diverters, production counters and a
  **jam watchdog** (a box parked on a sensor for 3 s latches `ALARM_JAM` and
  stops the line).
- **Factory-floor simulator** (`process.py`) — boxes are spawned, moved by a
  belt (speed driven by the `MOTOR` output), classified by a vision gate and
  sorted into chutes A/B by two animated pneumatic cylinders; type-C rejects
  run off the belt end.
- **Ladder HMI** (`hmi.py`, pygame) — live ladder diagram where every contact
  / coil / timer / counter is colored by its scan state, plus the animated
  factory view, on-screen START/STOP/RESET/E-STOP buttons and a tag table
  with forced-input highlighting.
- **IoT / SCADA link** (`mqtt_gateway.py`) — the complete tag table +
  status streamed to a public broker at 10 Hz; the dashboard can start/stop
  the line, acknowledge alarms, inject a jam, and **force inputs**.
- **Forcing** — inputs can be forced from the dashboard (highlighted amber),
  demonstrating real PLC I/O forcing workflows.

## Project structure

```
plcprogramming/
├── config.py            # broker, scan rate, factory geometry, palette
├── tags.py              # I/O map + forcing
├── ladder.py            # IEC-style ladder engine (contacts/coils/TON/CTU)
├── program.py           # the bottling-line ladder application
├── process.py           # conveyor / sensors / pushers / chutes simulator
├── hmi.py               # pygame ladder + factory + tag-table rendering
├── mqtt_gateway.py      # MQTT bridge (tags, status, commands)
├── main.py              # 60 FPS entry point (100 Hz scan)
├── make_preview.py      # headless PNG snapshot (portfolio image)
├── record_video.py      # headless MP4 export (portfolio video)
├── requirements.txt
└── dashboard/
    ├── index.html       # web HMI (MQTT.js + canvas)
    ├── preview.png
    └── simulation.mp4
```

## Quick start

```bash
pip install -r requirements.txt
python main.py                     # ladder HMI (60 FPS)
# keys: 1 start · 2 stop · 3 reset · 4 E-STOP · 5 jam sim · ESC quit
```

Open `dashboard/index.html` in a browser for the SCADA view — both link up
instantly over the free public broker.

## MQTT topics

| Topic                            | Direction       | Payload |
|----------------------------------|-----------------|---------|
| `plc/factory-01/tags`            | PLC → SCADA     | `{"tags":{...},"scan_us":12,"cycle":12345,"running":true}` |
| `plc/factory-01/status`          | PLC → SCADA     | `{"state":"RUN","alarm":false,"products_A":7,"products_B":5,...}` |
| `plc/factory-01/cmd`             | SCADA → PLC     | `{"cmd":"start"\|"stop"\|"reset"\|"estop"\|"jam"}` |
|                                  |                 | `{"cmd":"force","force":{"S2":true}}` |
