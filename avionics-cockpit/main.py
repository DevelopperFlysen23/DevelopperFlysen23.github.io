"""IoT Glass-Cockpit EFIS -- simulation entry point.

Run:  python main.py
Exit: ESC.  Keys: R = raw/filtered toggle, S = trigger stall demo.

A synthetic jet (or optionally an X-Plane/FlightGear UDP source) streams noisy
avionics measurements. A Kalman-based air data computer cleans them and drives
a full PFD plus an exterior 3D chase camera, while the telemetry is streamed
over MQTT to a ground-station dashboard.
"""

import math

import pygame

import config as C
from aircraft import Aircraft
from flight_computer import FlightComputer
from mqtt_gateway import MqttGateway
from pfd import PFD
from sensors import SensorModel
from view3d import View3D

try:
    from udp_source import UdpSource, map_to_state
    UDP_AVAILABLE = True
except ImportError:
    UDP_AVAILABLE = False


class CamState:
    """Namespace for the 3D camera when driven by an external UDP source."""

    def __init__(self):
        self.x = 0.0
        self.y = C.INIT_ALTITUDE_FT
        self.z = 0.0
        self.heading = C.INIT_HEADING_DEG
        self.pitch = 0.0
        self.roll = 0.0
        self.altitude = C.INIT_ALTITUDE_FT
        self.speed = C.INIT_SPEED_KT

    def integrate(self, st, dt):
        hdr = math.radians(self.heading)
        v = self.speed * 101.2686 / 3600.0
        self.x += math.sin(hdr) * v * dt
        self.z += -math.cos(hdr) * v * dt
        for k in ("heading", "pitch", "roll", "altitude", "speed"):
            if k in st:
                setattr(self, k, st[k])
        self.heading %= 360.0
        self.y = self.altitude


def build_pfd_data(filt, raw, show_raw, stall, spike, slip, g):
    return {
        "pitch_deg": raw["pitch_deg"] if show_raw else filt["pitch_deg"],
        "roll_deg": raw["roll_deg"] if show_raw else filt["roll_deg"],
        "heading_deg": raw["heading_deg"] if show_raw else filt["heading_deg"],
        "airspeed_kt": raw["airspeed_kt"] if show_raw else filt["airspeed_kt"],
        "altitude_ft": raw["altitude_ft"] if show_raw else filt["altitude_ft"],
        "vsi_fpm": raw["vsi_fpm"] if show_raw else filt["vsi_fpm"],
        "g": g,
        "ap": True,
        "mode": "HDG",
        "alt_hold": False,
        "stall": stall,
        "raw": show_raw,
        "alt_spike": spike,
        "slip": slip,
    }


class FilterQuality:
    """Noise-reduction metric: drop in high-frequency jitter (std of the
    signal derivative) achieved by the Kalman filter."""

    def __init__(self, window=60):
        self.window = window
        self.d_raw = []
        self.d_filt = []
        self._prev_raw = None
        self._prev_filt = None

    def update(self, raw, filt):
        if self._prev_raw is not None:
            self.d_raw.append(raw - self._prev_raw)
            self.d_filt.append(filt - self._prev_filt)
            if len(self.d_raw) > self.window:
                self.d_raw.pop(0)
                self.d_filt.pop(0)
        self._prev_raw = raw
        self._prev_filt = filt

    def percent(self):
        if len(self.d_raw) < 2:
            return 0.0
        import statistics
        s_raw = statistics.pstdev(self.d_raw)
        s_filt = statistics.pstdev(self.d_filt)
        if s_raw < 1e-6:
            return 100.0
        return max(0.0, 100.0 * (1.0 - s_filt / s_raw))


def main():
    pygame.init()
    screen = pygame.display.set_mode((C.WIN_W, C.WIN_H))
    pygame.display.set_caption("GLASS_COCKPIT EFIS :: AIRCRAFT AC-001")
    clock = pygame.time.Clock()

    ac = Aircraft()
    sensors = SensorModel()
    fc = FlightComputer()
    pfd = PFD()
    view = View3D()
    quality = FilterQuality()

    udp = None
    cam3d = CamState()
    if C.USE_UDP_SOURCE and UDP_AVAILABLE:
        udp = UdpSource().start()
        print("[AVIONICS] UDP source active (X-Plane/FlightGear)")

    show_raw = False
    stall_until = None
    tele_timer = 0.0

    def on_command(cmd):
        nonlocal show_raw, stall_until
        c = cmd.get("cmd", "")
        if c == "stall":
            stall_until = ac.t + 15.0
        elif c == "reset":
            nonlocal_restart()
        elif c == "raw":
            show_raw = True
        elif c == "filtered":
            show_raw = False
        if c:
            print(f"[MQTT] command received: {c}")

    def nonlocal_restart():
        nonlocal ac, sensors, fc
        ac = Aircraft()
        sensors = SensorModel()
        fc = FlightComputer()

    gw = MqttGateway(on_command=on_command).start()
    print("[AVIONICS] MQTT broker", C.MQTT_BROKER, "| topics aerodata/aircraft/AC-001/*")

    running = True
    while running:
        dt = clock.tick(C.FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    show_raw = not show_raw
                elif event.key == pygame.K_s:
                    stall_until = ac.t + 15.0

        if stall_until is not None:
            ac.set_override(stall_until, 78.0, 6.0)
            if ac.t >= stall_until:
                stall_until = None

        if udp:
            st = map_to_state(udp.latest())
            if st:
                cam3d.integrate(st, dt)
                ac.pitch, ac.roll = cam3d.pitch, cam3d.roll
                raw = st
            else:
                ac.update(dt)
                raw = sensors.measure(ac, dt)
        else:
            ac.update(dt)
            raw = sensors.measure(ac, dt)

        filt = fc.process(raw, dt)
        stall = filt["airspeed_kt"] < C.STALL_SPEED_KT
        spike = abs(raw["altitude_ft"] - filt["altitude_ft"]) > 80.0
        slip = max(-1.0, min(1.0, filt["roll_deg"] * 0.10))

        quality.update(raw["airspeed_kt"], filt["airspeed_kt"])

        data = build_pfd_data(filt, raw, show_raw, stall, spike, slip,
                              raw.get("g", 1.0))

        # ---- render ----
        pfd.render(screen, data)
        view.render(screen, ac if not udp else cam3d)
        overlay(screen, gw, show_raw, stall, quality.percent())

        # ---- IoT publish ----
        tele_timer += dt
        if tele_timer >= C.TELEMETRY_INTERVAL:
            tele_timer = 0.0
            gw.publish_telemetry({
                "aircraft_id": C.AIRCRAFT_ID,
                "time": round(ac.t, 2),
                "filtered": {k: round(v, 2) for k, v in filt.items()},
                "raw": {k: round(v, 2) for k, v in raw.items()},
                "stall": stall,
                "autopilot": "AP ON",
            })
            gw.publish_status({
                "aircraft_id": C.AIRCRAFT_ID,
                "state": "STALL" if stall else "AIRBORNE",
                "altitude_ft": round(filt["altitude_ft"]),
                "airspeed_kt": round(filt["airspeed_kt"], 1),
                "filter_noise_reduction_pct": round(quality.percent(), 1),
            })

        pygame.display.flip()

    pygame.quit()


def overlay(screen, gw, show_raw, stall, noise_reduction):
    font = pygame.font.SysFont("consolas", 13)
    mqtt = "MQTT: ONLINE" if gw.connected else "MQTT: OFFLINE"
    col = C.GREEN if gw.connected else C.RED
    screen.blit(font.render(mqtt, True, col), (30, C.WIN_H - 20))
    t = font.render(f"KALMAN NOISE REDUCTION {noise_reduction:5.1f}%", True, C.CYAN)
    screen.blit(t, (C.WIN_W - 330, C.WIN_H - 20))
    t = font.render("RAW" if show_raw else "KALMAN-FILTERED", True,
                    C.AMBER if show_raw else C.GREEN)
    screen.blit(t, (C.WIN_W - 170, C.WIN_H - 20))
    if stall:
        t = font.render("STALL WARNING ACTIVE", True, C.RED)
        screen.blit(t, (C.WIN_W // 2 - 90, C.WIN_H - 20))


if __name__ == "__main__":
    main()