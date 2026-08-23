"""Render a snapshot of the glass cockpit to a PNG (headless).

Run:  python make_preview.py  ->  dashboard/preview.png
"""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

import config as C
from aircraft import Aircraft
from flight_computer import FlightComputer
from main import build_pfd_data, overlay
from mqtt_gateway import MqttGateway
from pfd import PFD
from sensors import SensorModel
from view3d import View3D


def main():
    pygame.init()
    screen = pygame.Surface((C.WIN_W, C.WIN_H))

    ac = Aircraft()
    sensors = SensorModel()
    fc = FlightComputer()
    pfd = PFD()
    view = View3D()
    gw = MqttGateway()
    gw.connected = True

    dt = 1.0 / C.FPS
    # run ~26 s so we land mid right-turn (dynamic bank attitude)
    for i in range(int(26.0 / dt)):
        ac.update(dt)
        raw = sensors.measure(ac, dt)
        filt = fc.process(raw, dt)

    stall = filt["airspeed_kt"] < C.STALL_SPEED_KT
    spike = abs(raw["altitude_ft"] - filt["altitude_ft"]) > 80.0
    slip = max(-1.0, min(1.0, filt["roll_deg"] * 0.10))
    data = build_pfd_data(filt, raw, False, stall, spike, slip, raw.get("g", 1.0))

    pfd.render(screen, data)
    view.render(screen, ac)
    overlay(screen, gw, False, stall, 82.4)

    out = os.path.join(os.path.dirname(__file__), "dashboard", "preview.png")
    pygame.image.save(screen, out)
    print(f"preview saved -> {out}")
    pygame.quit()


if __name__ == "__main__":
    main()