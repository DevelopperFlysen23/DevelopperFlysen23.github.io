"""Differential-drive mobile robot: kinematics, virtual sensors and
autonomous wall-following controller.
"""

import math
from collections import deque

import config


# heading -> cell delta (screen coords: y grows downward)
# 0 east, 90 south, 180 west, 270 north
_DIRS = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}


class Robot:
    MODE_AUTO = "AUTO"
    MODE_MANUAL = "MANUAL"
    MODE_IDLE = "IDLE"
    MODE_GOAL = "GOAL_REACHED"

    def __init__(self, maze):
        self.maze = maze
        self.x, self.y = maze.start_world
        self.heading = 0.0          # degrees, 0 = east (screen y grows down)
        self.speed = 0.0
        self.mode = self.MODE_AUTO
        self.battery = 100.0
        self.distance = 0.0
        self.paused = False

        self.sensors = {k: config.SENSOR_MAX_RANGE for k in config.SENSOR_ANGLES}
        self.manual_dir = None       # last manual command ('forward', 'left', ...)
        self._path = None            # planned waypoint path (cell coords)
        self._target_cell = None     # current navigation waypoint

    # ------------------------------------------------------------------
    def set_mode(self, mode):
        if mode in (self.MODE_AUTO, self.MODE_MANUAL, self.MODE_IDLE):
            self.mode = mode
            if mode == self.MODE_IDLE:
                self.speed = 0.0
            if mode == self.MODE_AUTO:
                self._path = None       # force a fresh trajectory plan

    def manual(self, direction):
        """Apply a remote direction command (joystick from dashboard)."""
        self.mode = self.MODE_MANUAL
        self.manual_dir = direction
        self.manual_timer = 0.0

    # ------------------------------------------------------------------
    def update(self, dt):
        """Advance the simulation by dt seconds."""
        if self.paused:
            self.speed = 0.0
            return

        self._read_sensors()

        if self.mode == self.MODE_AUTO:
            self._autonomous_controller(dt)
        elif self.mode == self.MODE_MANUAL:
            self._manual_controller(dt)
        else:  # IDLE / GOAL_REACHED
            self.speed = 0.0

        if self._reached_goal():
            self.mode = self.MODE_GOAL
            self.speed = 0.0

        # Integrate motion
        dx = math.cos(math.radians(self.heading)) * self.speed * dt
        dy = math.sin(math.radians(self.heading)) * self.speed * dt
        self.distance += math.hypot(dx, dy)
        self.x += dx
        self.y += dy
        self.battery = max(0.0, self.battery - 0.006 * dt)

    # ------------------------------------------------------------------
    def _read_sensors(self):
        for name, off in config.SENSOR_ANGLES.items():
            self.sensors[name] = self.maze.raycast(
                self.x, self.y, self.heading + off, config.SENSOR_MAX_RANGE
            )

    def _reached_goal(self):
        gx, gy = self.maze.goal_world
        return math.hypot(self.x - gx, self.y - gy) < config.GOAL_RADIUS

    # ------------------------------------------------------------------
    def _plan_path(self):
        """BFS shortest path (in corridor cells) from current cell to goal."""
        w, h = self.maze.width, self.maze.height
        start = self.maze.world_to_cell(self.x, self.y)
        goal = self.maze.goal_cell
        prev = {start: None}
        q = deque([start])
        found = False
        while q:
            cur = q.popleft()
            if cur == goal:
                found = True
                break
            cx, cy = cur
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (cx + dx, cy + dy)
                if (n not in prev and 0 <= n[0] < w and 0 <= n[1] < h
                        and self._open_cell(n[0], n[1])
                        and self._open_passage(cx, cy, n[0], n[1])):
                    prev[n] = cur
                    q.append(n)
        path = []
        if found:
            node = goal
            while node is not None:
                path.append(node)
                node = prev[node]
            path.reverse()
        return path

    def _autonomous_controller(self, dt):
        """Trajectory planner + smooth waypoint following.

        A BFS shortest-path is computed over the maze cell grid (the map the
        robot receives over MQTT), then the robot steers from cell centre to
        cell centre while its virtual sensors watch for unexpected obstacles.
        """
        if self._path is None:
            self._path = self._plan_path()
            if self._path:
                self._target_cell = self._path.pop(0)

        if not self._path and self._target_cell is None:
            self.speed = 0.0
            return

        # Reached the current waypoint -> advance to the next one.
        if self._target_cell is not None:
            tcx, tcy = self._target_cell
            twx, twy = self.maze.cell_to_world(tcx, tcy)
            if math.hypot(twx - self.x, twy - self.y) < 5.0:
                self._target_cell = self._path.pop(0) if self._path else None

        if self._target_cell is None:
            self.speed = 0.0
            return

        twx, twy = self.maze.cell_to_world(*self._target_cell)
        desired = math.degrees(math.atan2(twy - self.y, twx - self.x)) % 360
        err = (desired - self.heading) % 360
        if err > 180:
            err -= 360

        if abs(err) < 2.0:
            self.heading = desired
            self.speed = config.ROBOT_SPEED
        else:
            step = config.ROBOT_TURN_RATE * 1.4 * dt
            if err > 0:
                self.heading = min(self.heading + step, self.heading + err)
            else:
                self.heading = max(self.heading - step, self.heading + err)
            self.speed = config.ROBOT_SPEED * 0.55

        # Hard safety: never drive through a wall.
        if self.maze.is_wall_at(self.x + math.cos(math.radians(self.heading)) * 8,
                                self.y + math.sin(math.radians(self.heading)) * 8):
            self.speed = 0.0

    def _open_cell(self, cx, cy):
        if 0 <= cx < self.maze.width and 0 <= cy < self.maze.height:
            return self.maze.grid[2 * cy + 1][2 * cx + 1] == 0
        return False

    def _open_passage(self, cx, cy, nx, ny):
        dx, dy = nx - cx, ny - cy
        return self.maze.grid[2 * cy + 1 + dy][2 * cx + 1 + dx] == 0

    def _manual_controller(self, dt):
        """Remote-controlled movement from the dashboard."""
        if self.manual_dir is None:
            self.speed = 0.0
            return
        d = self.manual_dir
        if d == "forward":
            self.speed = config.ROBOT_SPEED
        elif d == "backward":
            self.speed = -config.ROBOT_SPEED * 0.6
        elif d == "left":
            self.speed = config.ROBOT_SPEED * 0.5
            self.heading -= config.ROBOT_TURN_RATE * 1.4 * dt
        elif d == "right":
            self.speed = config.ROBOT_SPEED * 0.5
            self.heading += config.ROBOT_TURN_RATE * 1.4 * dt
        elif d == "stop":
            self.speed = 0.0

        # Safety: never drive through a wall.
        if self.maze.is_wall_at(self.x + math.cos(math.radians(self.heading)) * 10,
                                self.y + math.sin(math.radians(self.heading)) * 10):
            self.speed = 0.0

    # ------------------------------------------------------------------
    def telemetry(self):
        """Snapshot for MQTT publishing."""
        return {
            "robot_id": config.ROBOT_ID,
            "x": round(self.x, 2),
            "y": round(self.y, 2),
            "heading": round(self.heading, 1),
            "speed": round(abs(self.speed), 2),
            "mode": self.mode,
            "sensors": {k: round(v, 1) for k, v in self.sensors.items()},
            "battery": round(self.battery, 1),
            "distance": round(self.distance, 1),
        }

    def status(self):
        return {
            "robot_id": config.ROBOT_ID,
            "state": self.mode,
            "battery": round(self.battery, 1),
            "distance": round(self.distance, 1),
            "goal": self.maze.goal_world,
            "online": True,
        }