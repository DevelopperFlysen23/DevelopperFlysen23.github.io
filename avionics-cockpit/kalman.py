"""Kalman filtering for avionics sensor fusion.

Two classic implementations:

* KalmanFilter1D -- scalar tracking filter (air-speed, pitch, roll, heading).
* KalmanFilter2D -- position + velocity filter (altitude -> smooth climb rate).

Both estimate a clean signal from noisy measurements and are clocked at every
measurement step, exactly like an on-board air data computer would run them.
"""


class KalmanFilter1D:
    """1D (scalar) Kalman filter: predict -> update."""

    def __init__(self, process_noise=1e-3, measurement_noise=3.0, initial=0.0):
        self.q = process_noise     # process (model) noise covariance
        self.r = measurement_noise # measurement noise covariance
        self.x = initial           # state estimate
        self.p = 1.0               # error covariance

    def update(self, z):
        # predict
        self.p += self.q
        # update
        k = self.p / (self.p + self.r)   # Kalman gain
        self.x += k * (z - self.x)
        self.p *= (1.0 - k)
        return self.x


class KalmanFilter2D:
    """2D Kalman filter on [position, velocity], constant-velocity model.

    State vector x = [pos, vel]. Used for altitude so that the vertical speed
    estimate is the *differentiated and filtered* altitude, far less noisy than
    a direct numeric derivative.
    """

    def __init__(self, process_noise=0.05, measurement_noise=60.0,
                 initial_pos=0.0, initial_vel=0.0):
        self.q = process_noise
        self.r = measurement_noise
        self.x = [initial_pos, initial_vel]
        self.p = [[1.0, 0.0], [0.0, 1.0]]

    def update(self, z, dt):
        # --- predict (constant-velocity model, F = [[1, dt], [0, 1]]) ---
        x0, x1 = self.x
        xp0 = x0 + x1 * dt
        xp1 = x1
        p00 = self.p[0][0] + 2 * dt * self.p[0][1] + dt * dt * self.p[1][1] + self.q
        p01 = self.p[0][1] + dt * self.p[1][1]
        p10 = p01
        p11 = self.p[1][1] + self.q

        # --- update (H = [[1, 0]]) ---
        y = z - xp0                    # innovation
        s = p00 + self.r               # innovation covariance
        k0 = p00 / s                   # Kalman gains
        k1 = p10 / s

        x0 = xp0 + k0 * y
        x1 = xp1 + k1 * y
        p00 = (1 - k0) * p00
        p01 = (1 - k0) * p01
        p10 = p10 - k1 * p00
        p11 = p11 - k1 * p01

        self.x = [x0, x1]
        self.p = [[p00, p01], [p10, p11]]
        return x0, x1