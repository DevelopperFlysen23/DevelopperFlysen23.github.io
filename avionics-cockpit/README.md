# IoT Glass-Cockpit EFIS — Avionics Display System (PFD)

A fully software-based **Glass Cockpit / Primary Flight Display (PFD)** for a
connected aircraft, developed end-to-end on the PC — the same class of display
used in modern Airbus / Boeing cockpits.

```
+---------------------+   noisy data   +----------------------+   MQTT   +----------------------+
| Virtual aircraft    | -------------> | Kalman air-data      | -------> | Ground-station       |
| (6-DOF sim, UDP opt)|  raw sensors   | computer (filters)   | telemetry| dashboard (AHM)       |
+---------------------+                +----------------------+          +----------------------+
                                           | clean data
                                           v
                                  +----------------------+
                                  | PFD glass cockpit    |
                                  | + exterior 3D camera |
                                  +----------------------+
```

## Features

- **Avionics-grade PFD** — 3D-projected artificial horizon (sky/ground rotates
  with roll, translates with pitch), pitch ladder, bank scale + slip indicator,
  airspeed tape with colour arcs, altitude tape + baro, vertical-speed indicator,
  heading tape, mode annunciators and flashing **STALL / PULL UP** warnings.
- **Exterior 3D chase camera** — a small software 3D renderer (no GPU deps)
  follows the jet over a perspective ground grid, oriented by live attitude.
- **Signal processing** — raw IMU / air-data measurements are polluted with
  Gaussian noise, drifting bias and sensor glitches, then cleaned by a real
  **Kalman filter** (1D scalar filters + a 2D position/velocity filter for
  altitude → smooth V/S). The PFD shows a **% noise reduction** metric.
- **Aeronautical networking** — optional **UDP** ingestion compatible with
  X-Plane (DATAX) and FlightGear (generic protocol); otherwise a built-in
  6-DOF synthetic jet flies a scripted profile (climb, banks, stall, recovery).
- **IoT / Aircraft Health Monitoring** — filtered + raw telemetry streamed to a
  public broker (`broker.hivemq.com`) at 10 Hz; a ground-station dashboard shows
  live instruments, raw-vs-filtered charts and sends remote commands.

## Project structure

```
avionics-cockpit/
├── config.py            # MQTT topics, sim initial conditions, EFIS palette
├── aircraft.py          # synthetic 6-DOF flight dynamics + autopilot profile
├── sensors.py           # virtual avionics sensors (noise, bias, glitches)
├── kalman.py            # KalmanFilter1D + KalmanFilter2D (air data computer core)
├── flight_computer.py   # sensor fusion: raw measurements -> filtered state
├── udp_source.py        # optional X-Plane / FlightGear UDP ingestion
├── mqtt_gateway.py      # MQTT bridge (publish telemetry, subscribe commands)
├── pfd.py               # PFD glass-cockpit rendering
├── view3d.py            # exterior 3D chase-camera renderer
├── main.py              # 60 FPS entry point
├── make_preview.py      # headless PNG snapshot (portfolio image)
├── record_video.py      # headless MP4 export (portfolio video)
├── requirements.txt
└── dashboard/
    ├── index.html       # ground-station dashboard (MQTT.js + canvas)
    ├── preview.png
    └── simulation.mp4
```

## Quick start

```bash
pip install -r requirements.txt
python main.py                 # opens the glass cockpit (60 FPS)
# keys: ESC quit · R raw/filtered toggle · S trigger stall demo
```

Open `dashboard/index.html` in a browser for the ground-station view — both link
up instantly over the free public broker.

## MQTT topics

| Topic                                   | Direction       | Payload |
|-----------------------------------------|-----------------|---------|
| `aerodata/aircraft/AC-001/telemetry`    | aircraft → ground | `{"filtered":{...},"raw":{...},"stall":bool,...}` |
| `aerodata/aircraft/AC-001/status`       | aircraft → ground | `{"state","altitude_ft","airspeed_kt","filter_noise_reduction_pct"}` |
| `aerodata/aircraft/AC-001/cmd`          | ground → aircraft | `{"cmd":"stall"\|"reset"\|"raw"\|"filtered"}` |

## Notes

- To feed data from a real simulator, set `USE_UDP_SOURCE = True` in `config.py`
  and run X-Plane (data output port 49003) or FlightGear (generic, port 5501).
- The 6-DOF synthetic model keeps the whole demo 100% on the PC with no
  hardware or internet dependency for the core display.