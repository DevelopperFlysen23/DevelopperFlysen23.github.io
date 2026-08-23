"""Render a snapshot of the PLC HMI to a PNG (headless).

Run:  python make_preview.py  ->  dashboard/preview.png
"""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

import config as C
from main import create_system


def main():
    pygame.init()
    screen = pygame.Surface((C.WIN_W, C.WIN_H))
    plc, process, hmi, gw = create_system()

    releases = []

    def pulse(tag):
        plc.tags[tag].set(True)
        releases.append((tag, None))

    plc.set_running(True)
    pulse("START_PB")
    releases[0] = (releases[0][0], 15.0)   # keep START_PB held this time

    dt = 1.0 / C.FPS
    t = 0.0
    while t < 15.0:
        for tag, at in list(releases):
            if at is not None and t >= at:
                plc.tags[tag].set(False)
                releases.remove((tag, at))
        scan_acc = 0.0
        scan_acc += dt
        while scan_acc >= C.SCAN_INTERVAL:
            plc.scan(C.SCAN_INTERVAL)
            scan_acc -= C.SCAN_INTERVAL
        process.update(dt)
        t += dt

    hmi.render(screen)
    out = os.path.join(os.path.dirname(__file__), "dashboard", "preview.png")
    pygame.image.save(screen, out)
    print(f"preview saved -> {out}")
    pygame.quit()


if __name__ == "__main__":
    main()