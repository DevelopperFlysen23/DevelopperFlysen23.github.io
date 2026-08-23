"""Synthetic 6-DOF flight dynamics -- the virtual aircraft.

Replaces an external flight simulator: a small jet flies a scripted autopilot
profile (climb, banks, level-off, a stall event and recovery) with realistic
first-order response dynamics and light turbulence. The resulting *true* state
is what the virtual sensors measure.
"""

import math
import random

import config

FT_PER_KT = 101.2686      # ft per hour per knot
FT_TO_FPM = 60.0


class Aircraft:
    def __init__(self):
        self.t = 0.0
        self.altitude = config.INIT_ALTITUDE_FT
        self.speed = config.INIT_SPEED_KT
        self.heading = config.INIT_HEADING_DEG
        self.pitch = config.INIT_PITCH_DEG
        self.roll = config.INIT_ROLL_DEG
        self.climb_rate = config.INIT_VSI_FPM
        self.g = 1.0

        # world position (east = +x, north = -z, up = +y)
        self.x = 0.0
        self.y = config.INIT_ALTITUDE_FT
        self.z = 0.0

        self.throttle = 0.7
        self.autopilot = "AP ON"
        self._rng = random.Random(11)
        self.override = None       # (until_time, speed_kt, pitch_deg) demo override

        # autopilot profile: (end_time, target_roll, target_pitch, target_speed)
        self.profile = [
            (18.0, 0.0, 9.0, 200.0),      # departure climb
            (42.0, 26.0, 4.0, 215.0),     # right turn (bank right)
            (68.0, -30.0, 3.0, 215.0),    # left turn
            (82.0, 0.0, 0.0, 205.0),      # level cruise
            (96.0, 0.0, 6.0, 88.0),       # STALL demo (nose up, throttles idle)
            (112.0, 0.0, -14.0, 245.0),   # recovery dive
            (9999.0, 0.0, 7.0, 195.0),    # cruise-climb
        ]

    # ------------------------------------------------------------------
    def update(self, dt):
        self.t += dt
        target = self._current_target()
        roll_t, pitch_t, speed_t = target

        # First-order dynamics toward autopilot targets.
        self.roll += self._approach(self.roll, roll_t, 34.0, dt)
        self.pitch += self._approach(self.pitch, pitch_t, 7.0, dt)
        self.speed += self._approach(self.speed, speed_t, 9.0, dt)
        self.throttle = max(0.0, min(1.0, self.throttle + (0.75 - self.throttle) * 0.05))

        # Light turbulence (gaussian noise on attitude).
        self.roll += self._rng.gauss(0.0, 0.6) * dt
        self.pitch += self._rng.gauss(0.0, 0.5) * dt

        # Kinematics.
        v_fts = self.speed * FT_PER_KT / 3600.0
        self.climb_rate = v_fts * math.sin(math.radians(self.pitch)) * FT_TO_FPM

        turn_rate = (32.174 * math.tan(math.radians(self.roll))) / max(v_fts, 1.0)
        self.heading = (self.heading + math.degrees(turn_rate) * dt) % 360.0

        self.altitude += self.climb_rate / FT_TO_FPM * dt
        self.altitude = max(0.0, self.altitude)

        hdr = math.radians(self.heading)
        self.x += math.sin(hdr) * v_fts * dt
        self.z += -math.cos(hdr) * v_fts * dt
        self.y = self.altitude

        # Load factor during bank.
        self.g = 1.0 / max(math.cos(math.radians(self.roll)), 0.3)

    def _current_target(self):
        if self.override and self.t <= self.override[0]:
            return 0.0, self.override[2], self.override[1]
        for end, roll, pitch, speed in self.profile:
            if self.t <= end:
                return roll, pitch, speed
        return self.profile[-1][1:]

    @staticmethod
    def _approach(current, target, rate, dt):
        diff = target - current
        step = rate * dt
        return max(-step, min(step, diff))

    # ------------------------------------------------------------------
    def state(self):
        """Clean (true) state -- what the sensors *should* report."""
        return {
            "time": round(self.t, 2),
            "altitude_ft": round(self.altitude, 1),
            "airspeed_kt": round(self.speed, 1),
            "heading_deg": round(self.heading % 360.0, 1),
            "pitch_deg": round(self.pitch, 1),
            "roll_deg": round(self.roll, 1),
            "vsi_fpm": round(self.climb_rate, 1),
            "g": round(self.g, 2),
            "autopilot": self.autopilot,
        }