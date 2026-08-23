"""On-board air data computer: fuses the raw sensor stream through Kalman
filters and produces the clean values the PFD displays.
"""

import config
from kalman import KalmanFilter1D, KalmanFilter2D


class FlightComputer:
    def __init__(self):
        self.kf_ias = KalmanFilter1D(0.05, 9.0, config.INIT_SPEED_KT)
        self.kf_alt = KalmanFilter2D(0.5, 80.0, config.INIT_ALTITUDE_FT, 0.0)
        self.kf_pitch = KalmanFilter1D(0.02, 0.6, config.INIT_PITCH_DEG)
        self.kf_roll = KalmanFilter1D(0.02, 0.7, config.INIT_ROLL_DEG)
        self.kf_hdg = KalmanFilter1D(0.02, 0.5, config.INIT_HEADING_DEG)
        self._hdg_cont = config.INIT_HEADING_DEG   # unwrapped continuous heading

    def process(self, raw, dt):
        """raw: dict of noisy measurements -> dict of filtered values."""
        ias = self.kf_ias.update(raw["airspeed_kt"])
        alt, vel = self.kf_alt.update(raw["altitude_ft"], max(dt, 1e-4))
        vsi = vel * 60.0                       # ft/s -> ft/min
        pitch = self.kf_pitch.update(raw["pitch_deg"])
        roll = self.kf_roll.update(raw["roll_deg"])

        # circular heading filtering via unwrapped angle
        mod = self._hdg_cont % 360.0
        err = (raw["heading_deg"] - mod + 540.0) % 360.0 - 180.0
        self._hdg_cont = self.kf_hdg.update(self._hdg_cont + err)
        hdg = self._hdg_cont % 360.0

        return {
            "airspeed_kt": ias,
            "altitude_ft": alt,
            "vsi_fpm": vsi,
            "pitch_deg": pitch,
            "roll_deg": roll,
            "heading_deg": hdg,
            "g": raw.get("g", 1.0),
        }