"""Render a snapshot of the simulation to a PNG (headless).

Used to generate the portfolio preview image without opening a window.

Run:  python make_preview.py  ->  dashboard/preview.png
"""

import math
import os

import pygame

import config
from main import (build_maze_and_robot, draw_goal, draw_hud, draw_maze,
                  draw_robot, draw_sensors)
from mqtt_client import MqttBridge
from robot import Robot


def main():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    pygame.init()
    maze, robot = build_maze_and_robot()
    robot.set_mode(Robot.MODE_AUTO)
    robot.heading = 90.0

    surface = pygame.Surface((config.WORLD_W * config.TILE,
                              config.WORLD_H * config.TILE))
    bridge = MqttBridge()
    bridge.connected = True

    # Run a short autonomous burst so the robot leaves a visible trail.
    path = []
    for i in range(240):
        robot.update(1.0 / config.FPS)
        path.append((robot.x, robot.y))

    surface.fill(config.COL_BG)
    draw_maze(surface, maze)
    draw_goal(surface, maze)
    if len(path) > 1:
        pygame.draw.lines(surface, config.COL_PATH, False,
                          [(int(px), int(py)) for px, py in path], 2)
    draw_sensors(surface, robot)
    draw_robot(surface, robot)
    draw_hud(surface, robot, bridge, maze)

    out = os.path.join(os.path.dirname(__file__), "dashboard", "preview.png")
    pygame.image.save(surface, out)
    print(f"preview saved -> {out}")
    pygame.quit()


if __name__ == "__main__":
    main()