import numpy as np


class TrapezoidalProfile:
    """Trapezoidal velocity trajectory generator.

    Plans a motion of total displacement `distance` subject to a maximum
    velocity `vmax` and maximum acceleration `amax` over a single axis.
    """

    def __init__(self, distance, vmax, amax, dt=0.001):
        self.distance = float(distance)
        self.vmax = float(vmax)
        self.amax = float(amax)
        self.dt = float(dt)
        self.td, self.ta, self.tc = self._build()

    def _build(self):
        d = abs(self.distance)
        if self.vmax <= 0.0 or self.amax <= 0.0:
            raise ValueError("vmax and amax must be positive")

        t_accel = self.vmax / self.amax
        d_accel = 0.5 * self.amax * t_accel * t_accel
        if 2.0 * d_accel >= d:
            # Triangular profile: no cruise phase.
            t_accel = np.sqrt(d / self.amax)
            v_peak = self.amax * t_accel
            t_cruise = 0.0
        else:
            v_peak = self.vmax
            d_cruise = d - 2.0 * d_accel
            t_cruise = d_cruise / v_peak
        total = 2.0 * t_accel + t_cruise
        return total, t_accel, t_cruise

    def sample(self, t):
        """Return (position, velocity, acceleration) at time t."""
        if t <= 0.0:
            return 0.0, 0.0, 0.0
        if t >= self.td:
            return self.distance, 0.0, 0.0

        d = self.distance
        sign = np.sign(d)
        ta = self.ta
        tc = self.tc
        if t < ta:
            a = sign * self.amax
            v = sign * self.amax * t
            p = sign * 0.5 * self.amax * t * t
        elif t < ta + tc:
            a = 0.0
            v = sign * self.amax * ta
            p = sign * (0.5 * self.amax * ta * ta + v * (t - ta))
        else:
            td = t - ta - tc
            a = -sign * self.amax
            v = sign * self.amax * (ta - td)
            p_accel = sign * (0.5 * self.amax * ta * ta + (self.amax * ta) * tc)
            p = p_accel + sign * (self.amax * ta * td - 0.5 * self.amax * td * td)
        return p, v, a

    def generate(self):
        """Generate a full trajectory as a list of samples."""
        n = int(self.td / self.dt) + 1
        return [self.sample(i * self.dt) for i in range(n)]


if __name__ == "__main__":
    prof = TrapezoidalProfile(2.0, 1.0, 2.0, dt=0.01)
    samples = prof.generate()
    print("duration:", prof.td, "samples:", len(samples))
    print("final position:", samples[-1][0])
