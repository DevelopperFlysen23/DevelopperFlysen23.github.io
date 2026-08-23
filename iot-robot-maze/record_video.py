"""Record the simulation to an MP4 video (headless).

Uses the bundled ffmpeg binary from imageio-ffmpeg to encode the rendered
frames into dashboard/simulation.mp4.

Run:  python record_video.py
"""

import os
import subprocess

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import imageio_ffmpeg
import pygame

import config
from main import (build_maze_and_robot, draw_goal, draw_hud, draw_maze,
                  draw_robot, draw_sensors)
from mqtt_client import MqttBridge
from robot import Robot


def main():
    W = config.WORLD_W * config.TILE
    H = config.WORLD_H * config.TILE
    pygame.init()
    screen = pygame.Surface((W, H))

    maze, robot = build_maze_and_robot()
    bridge = MqttBridge()
    bridge.connected = True

    fps = 60
    max_duration = 70.0            # safety cap
    max_frames = int(fps * max_duration)
    out = os.path.join(os.path.dirname(__file__), "dashboard", "simulation.mp4")

    exe = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        exe, "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
        "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22", "-preset", "fast",
        "-movflags", "+faststart",
        out,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    dt = 1.0 / fps
    path = []
    goal_frames = 0
    frame = 0

    try:
        while frame < max_frames:
            robot.update(dt)
            path.append((robot.x, robot.y))

            screen.fill(config.COL_BG)
            draw_maze(screen, maze)
            draw_goal(screen, maze)
            if len(path) > 1:
                pygame.draw.lines(screen, config.COL_PATH, False,
                                  [(int(px), int(py)) for px, py in path], 1)
            draw_sensors(screen, robot)
            draw_robot(screen, robot)
            draw_hud(screen, robot, bridge, maze)

            proc.stdin.write(pygame.image.tobytes(screen, "RGB"))
            frame += 1

            if robot.mode == Robot.MODE_GOAL:
                goal_frames += 1
                if goal_frames >= fps * 3:      # hold ~3s at the goal
                    break
    finally:
        proc.stdin.close()
        proc.wait()

    print(f"recorded {frame} frames ({frame/fps:.1f}s)")
    print(f"video saved -> {out}")
    pygame.quit()


if __name__ == "__main__":
    main()