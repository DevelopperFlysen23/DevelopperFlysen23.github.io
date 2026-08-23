"""Record the glass cockpit to an MP4 video (headless).

Encodes rendered frames with the bundled imageio-ffmpeg binary to
dashboard/simulation.mp4. The flight profile includes a climb, banks, a stall
event and recovery, so the video shows off the whole PFD.

Run:  python record_video.py
"""

import os
import subprocess

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import imageio_ffmpeg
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

    fps = 30
    dt = 1.0 / C.FPS
    max_frames = int(60.0 * fps)
    out = os.path.join(os.path.dirname(__file__), "dashboard", "simulation.mp4")

    exe = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        exe, "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{C.WIN_W}x{C.WIN_H}",
        "-r", str(fps), "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", "-preset", "veryfast",
        "-threads", "0", "-movflags", "+faststart", out,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    frame = 0
    sim_time = 0.0
    sim_frame = 0
    try:
        while frame < max_frames:
            # step sim at 60 Hz, capture at 30 fps (every 2nd sim frame)
            for _ in range(2):
                ac.update(dt)
                raw = sensors.measure(ac, dt)
                filt = fc.process(raw, dt)
                sim_time += dt
            sim_frame += 2

            stall = filt["airspeed_kt"] < C.STALL_SPEED_KT
            spike = abs(raw["altitude_ft"] - filt["altitude_ft"]) > 80.0
            slip = max(-1.0, min(1.0, filt["roll_deg"] * 0.10))
            data = build_pfd_data(filt, raw, False, stall, spike, slip,
                                  raw.get("g", 1.0))

            pfd.render(screen, data)
            view.render(screen, ac)
            overlay(screen, gw, False, stall, 82.0)

            proc.stdin.write(pygame.image.tobytes(screen, "RGB"))
            frame += 1
    finally:
        proc.stdin.close()
        proc.wait()

    print(f"recorded {frame} frames ({frame/fps:.1f}s)")
    print(f"video saved -> {out}")
    pygame.quit()


if __name__ == "__main__":
    main()