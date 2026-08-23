"""Record the PLC HMI to an MP4 (headless).

Encodes rendered frames with the bundled imageio-ffmpeg binary to
dashboard/simulation.mp4. The 55 s demo shows: line startup, product sorting
(types A/B into two chutes with live counters), a jam injection -> TON
watchdog -> ALARM_JAM stops the line, then RESET + restart.

Run:  python record_video.py
"""

import os
import subprocess

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import imageio_ffmpeg
import pygame

import config as C
from main import create_system


def main():
    pygame.init()
    screen = pygame.Surface((C.WIN_W, C.WIN_H))
    plc, process, hmi, gw = create_system()

    releases = []

    def pulse(tag, hold=0.18):
        plc.tags[tag].set(True)
        releases.append((tag, 0.0 + hold))

    events = []
    events.append((1.0, lambda: (plc.set_running(True), pulse("START_PB"))))
    events.append((24.0, lambda: process.stick_box_at_s2()))
    events.append((33.0, lambda: pulse("RESET_PB")))
    events.append((35.0, lambda: (plc.set_running(True), pulse("START_PB"))))
    events.sort()

    fps = 30
    dt = 1.0 / C.FPS
    max_frames = int(55.0 * fps)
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
    t = 0.0
    fired = [False] * len(events)
    try:
        while frame < max_frames:
            for _ in range(2):
                t += dt
                for i, (et, fn) in enumerate(events):
                    if not fired[i] and t >= et:
                        fn()
                        fired[i] = True
                for tag, at in list(releases):
                    if t >= at:
                        plc.tags[tag].set(False)
                        releases.remove((tag, at))
                scan_acc = dt
                while scan_acc >= C.SCAN_INTERVAL:
                    plc.scan(C.SCAN_INTERVAL)
                    scan_acc -= C.SCAN_INTERVAL
                process.update(dt)

            hmi.render(screen)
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