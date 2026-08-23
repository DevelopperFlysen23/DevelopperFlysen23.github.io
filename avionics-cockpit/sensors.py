"""Virtual avionics sensors.

Adds realistic measurement imperfections to the true aircraft state: gaussian
noise, slowly drifting biases, and occasional sensor glitches/spikes -- the raw
data stream that the Kalman filter must clean before the PFD displays it.
"""

import math
import random

import config


class SensorModel:
    def __init__(self, seed=7):
        self._rng = random.Random(seed)
        # slowly wandering biases per channel
        self.bias = {
            "airspeed": 2.5, "altitude": -18.0, "pitch": 0.8,
            "roll": -0.6, "vsi": 40.0,
        }
        self._glitch_timer = 0.0

    def measure(self, ac, dt):
        """Return raw, noisy measurements of the true state."""
        s = ac.state()

        # drifting bias (random walk)
        for k in self.bias:
            self.bias[k] += self._rng.gauss(0.0, 0.5) * dt
            self.bias[k] = max(-40.0, min(40.0, self.bias[k]))

        raw = {
            "airspeed_kt": s["airspeed_kt"] + self.bias["airspeed"] + self._rng.gauss(0.0, 1.8),
            "altitude_ft": s["altitude_ft"] + self.bias["altitude"] + self._rng.gauss(0.0, 7.0),
            "pitch_deg": s["pitch_deg"] + self.bias["pitch"] + self._rng.gauss(0.0, 0.45),
            "roll_deg": s["roll_deg"] + self.bias["roll"] + self._rng.gauss(0.0, 0.55),
            "heading_deg": (s["heading_deg"] + self._rng.gauss(0.0, 0.4)) % 360.0,
            "vsi_fpm": s["vsi_fpm"] + self.bias["vsi"] + self._rng.gauss(0.0, 60.0),
            "g": s["g"] + self._rng.gauss(0.0, 0.03),
        }

        # occasional hard glitch / dropout on the airspeed channel
        self._glitch_timer -= dt
        if self._glitch_timer <= 0:
            self._glitch_timer = self._rng.uniform(6.0, 14.0)
            if self._rng.random() < 0.5:
                raw["airspeed_kt"] += self._rng.uniform(-35, 35)
                raw["altitude_ft"] += self._rng.uniform(-120, 120)

        return raw