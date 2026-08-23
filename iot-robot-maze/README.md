# IoT AUTONOMOUS MOBILE ROBOT -- Maze-01

A fully software-based IoT robotics project: an **autonomous mobile robot** that
navigates a 2D maze, streams its live telemetry to the cloud over **MQTT**, and
is remotely commanded from a **web dashboard** -- no physical hardware needed.

```
┌─────────────────┐   MQTT publish    ┌──────────────────┐   MQTT subscribe   ┌─────────────────────┐
│ robot_sim (pygame)│ ── telemetry ──▶ │  public broker   │ ◀── commands ────── │  web dashboard (html/js)│
│   sensors · AI     │   map/status    │ broker.hivemq.com │                     │  live maze · joystick  │
└─────────────────┘                  └──────────────────┘                     └─────────────────────┘
```

## Features

- **Autonomous navigation** -- a virtual mobile robot plans a BFS shortest-path
  trajectory through a procedurally-generated perfect maze and follows it
  cell-by-cell while 3 simulated distance sensors (front / left / right) watch
  for obstacles.
- **IoT / MQTT** -- real-time telemetry (position, heading, sensors, battery)
  published to a free public broker (`broker.hivemq.com`) and consumed by the dashboard.
- **Remote control** -- the web dashboard sends `start` / `stop` / directional
  commands back over MQTT; the robot switches between AUTO and MANUAL modes.
- **Web dashboard** -- live maze render, real-time path trail, sensor readouts,
  battery gauge, and an on-screen joystick. Zero backend required (MQTT.js + broker).
- **Industrial-green aesthetic** matching the owner's portfolio.

## Project structure

```
iot-robot-maze/
├── config.py            # broker, topics, maze + robot tuning, palette
├── maze.py              # recursive-backtracker maze + raycasting + world helpers
├── robot.py             # differential-drive kinematics + virtual sensors + AI controller
├── mqtt_client.py       # MQTT bridge (publish telemetry, subscribe commands)
├── main.py              # pygame simulation entry point
├── make_preview.py      # headless PNG snapshot (for portfolio image)
├── record_video.py      # export a headless MP4 recording of the run
├── requirements.txt
└── dashboard/
    ├── index.html       # web dashboard (MQTT.js + canvas)
    ├── preview.png      # generated screenshot
    └── simulation.mp4   # generated demo video
```

## Quick start

```bash
# 1. install dependencies
pip install -r requirements.txt

# 2. launch the robot simulation (window opens)
python main.py

# 3. open the dashboard in your browser
#    dashboard/index.html   (or serve it: python -m http.server 8080 -d dashboard)
```

Both connect to the free public broker `broker.hivemq.com:1883`, so they
communicate instantly. Press `ESC` in the simulation window to exit.

## MQTT topics

| Topic                              | Direction        | Payload |
|------------------------------------|------------------|---------|
| `industrial/robot/maze-01/telemetry` | robot → cloud    | `{"x","y","heading","speed","mode","sensors","battery","distance"}` |
| `industrial/robot/maze-01/status`    | robot → cloud    | `{"state","battery","distance","goal"}` |
| `industrial/robot/maze-01/map`       | robot → cloud    | maze grid (JSON) |
| `industrial/robot/maze-01/map/get`   | dashboard → robot | `GET` (request maze) |
| `industrial/robot/maze-01/cmd`       | dashboard → robot | `{"cmd":"start"\|"stop"\|"auto"\|"forward"\|"backward"\|"left"\|"right"\|"pause"\|"resume"}` |

## Notes

- The maze is deterministic (seed `42`) and fully connected, so the BFS planner
  always finds a valid path and the robot reliably reaches the goal (~60 s run).
- Replace the broker/topics in `config.py` for a private Mosquitto/HiveMQ broker.