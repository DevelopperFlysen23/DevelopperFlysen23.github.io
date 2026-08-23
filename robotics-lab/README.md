# robotics-lab

Interactive robot simulation toolkit for a 2-link planar arm. The frontend
(`index.html`, `css/`, `js/`) provides the visualization while the backend
modules below supply the computational core.

## Modules

### Python (`python/`)

- `kinematics.py` — forward and inverse kinematics for a 2-link planar arm
  using NumPy. Exposes `fk(theta1, theta2)` and `ik(x, y)`. `ik` returns the
  elbow-up solution and raises `ValueError` when the target lies outside the
  reachable workspace.
- `trajectory.py` — `TrapezoidalProfile`, a trapezoidal velocity trajectory
  generator with acceleration, cruise, and deceleration phases. Supports both
  trapezoidal and triangular (short move) profiles with `sample(t)` and
  `generate()`.
- `control.py` — `PIDController`, a discrete PID controller with clamping
  anti-windup for stable real-time control loops.

### C++ (`cpp/`)

- `rt_loop.cpp` — real-time control loop skeleton. Reads encoder values,
  runs a PID at a fixed `dt`, and writes saturated PWM outputs. Standard
  library only.

### Rust (`rust/sim/`)

- `src/main.rs` — `robot_sim` crate implementing forward kinematics and a
  fixed-step simulation loop that prints joint angles each tick. No external
  dependencies; edition 2021.

## Running

Python:

```
cd python
pip install -r requirements.txt
python kinematics.py
python trajectory.py
python control.py
```

Rust:

```
cd rust/sim
cargo run
```

C++ (Linux/macOS with g++):

```
g++ -O2 -std=c++17 cpp/rt_loop.cpp -o rt_loop
./rt_loop
```

## License

MIT — see `LICENSE`.
