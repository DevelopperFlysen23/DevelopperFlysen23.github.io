"""IoT Autonomous Mobile Robot -- simulation entry point.

Run:  python main.py
Exit: ESC or close the window.

The robot is driven by an autonomous wall-following controller while its
telemetry (position, heading, virtual sensors) is streamed over MQTT. A web
dashboard can monitor the live map and send remote commands.
"""

import math
import sys

import pygame

import config
from maze import Maze
from mqtt_client import MqttBridge
from robot import Robot


def build_maze_and_robot():
    maze = Maze()
    return maze, Robot(maze)


def command_handler(robot, bridge):
    def _handle(cmd):
        c = cmd.get("cmd", "")
        if c == "start":
            robot.set_mode(Robot.MODE_AUTO)
        elif c == "stop":
            robot.set_mode(Robot.MODE_IDLE)
        elif c == "auto":
            robot.set_mode(Robot.MODE_AUTO)
            robot.paused = False
        elif c in ("forward", "backward", "left", "right", "stop"):
            robot.manual(c)
        elif c == "pause":
            robot.paused = True
        elif c == "resume":
            robot.paused = False
        if c:
            print(f"[MQTT] command received: {c}")
    return _handle


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------
def draw_maze(surface, maze):
    for ty in range(maze.tiles_h):
        for tx in range(maze.tiles_w):
            rect = pygame.Rect(tx * config.TILE, ty * config.TILE,
                               config.TILE, config.TILE)
            if maze.is_wall_tile(tx, ty):
                pygame.draw.rect(surface, config.COL_WALL, rect)
                pygame.draw.rect(surface, config.COL_WALL_EDGE, rect, 1)
            else:
                pygame.draw.rect(surface, config.COL_GRID, rect, 1)


def draw_goal(surface, maze):
    gx, gy = maze.goal_world
    center = (int(gx), int(gy))
    pygame.draw.circle(surface, config.COL_GOAL, center, 10)
    pygame.draw.circle(surface, (0, 0, 0), center, 10, 2)
    pygame.draw.circle(surface, config.COL_GOAL, center, 3)


def draw_sensors(surface, robot):
    for name, off in config.SENSOR_ANGLES.items():
        r = robot.sensors[name]
        a = math.radians(robot.heading + off)
        tip = (int(robot.x + math.cos(a) * r), int(robot.y + math.sin(a) * r))
        color = config.COL_ORANGE if r < config.OBSTACLE_AHEAD else config.COL_SENSOR
        pygame.draw.line(surface, color, (int(robot.x), int(robot.y)), tip, 1)


def draw_robot(surface, robot):
    cx, cy = int(robot.x), int(robot.y)
    a = math.radians(robot.heading)
    pygame.draw.circle(surface, config.COL_ROBOT_BODY, (cx, cy), config.ROBOT_RADIUS)
    pygame.draw.circle(surface, config.COL_ORANGE, (cx, cy), config.ROBOT_RADIUS, 2)
    tip = (cx + int(math.cos(a) * config.ROBOT_RADIUS),
           cy + int(math.sin(a) * config.ROBOT_RADIUS))
    pygame.draw.line(surface, config.COL_ROBOT_HEAD, (cx, cy), tip, 3)


def draw_hud(surface, robot, bridge, maze):
    font = pygame.font.SysFont("consolas", 14)
    s = robot.sensors
    lines = [
        f"MODE      : {robot.mode}",
        f"POSITION  : ({robot.x:6.1f}, {robot.y:6.1f})",
        f"HEADING   : {robot.heading:6.1f} deg",
        f"SPEED     : {abs(robot.speed):5.2f} u/s",
        f"BATTERY   : {robot.battery:5.1f} %",
        f"DISTANCE  : {robot.distance:6.1f} u",
        f"SENSOR F  : {s['front']:5.1f}",
        f"SENSOR L  : {s['left']:5.1f}",
        f"SENSOR R  : {s['right']:5.1f}",
        f"GOAL      : ({maze.goal_world[0]:.0f}, {maze.goal_world[1]:.0f})",
    ]
    y = 10
    for line in lines:
        color = config.COL_AMBER if line.startswith("MODE") else config.COL_TEXT
        surface.blit(font.render(line, True, color), (10, y))
        y += 18

    mqtt_txt = "MQTT: ONLINE" if bridge.connected else "MQTT: OFFLINE"
    color = config.COL_ORANGE if not bridge.connected else config.COL_ORANGE
    surface.blit(font.render(mqtt_txt, True, color),
                 (config.WORLD_W * config.TILE - 160, 10))


# ---------------------------------------------------------------------------
# Main loop
# ---------------------------------------------------------------------------
def run(maze, robot, bridge, headless=False, frames=None):
    pygame.init()
    screen = pygame.display.set_mode((config.WORLD_W * config.TILE,
                                      config.WORLD_H * config.TILE))
    pygame.display.set_caption(config.WINDOW_TITLE)
    clock = pygame.time.Clock()

    path_points = []
    tele_timer = 0.0
    running = True
    frame = 0

    while running:
        dt = clock.tick(config.FPS) / 1000.0
        frame += 1

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    robot.set_mode(Robot.MODE_IDLE if robot.mode != Robot.MODE_IDLE
                                   else Robot.MODE_AUTO)

        robot.update(dt)
        path_points.append((robot.x, robot.y))

        tele_timer += dt
        if tele_timer >= config.TELEMETRY_INTERVAL:
            tele_timer = 0.0
            bridge.publish_telemetry(robot)

        # ---- draw ----
        screen.fill(config.COL_BG)
        draw_maze(screen, maze)
        draw_goal(screen, maze)

        if len(path_points) > 1:
            pygame.draw.lines(screen, config.COL_PATH, False,
                              [(int(px), int(py)) for px, py in path_points], 1)
        draw_sensors(screen, robot)
        draw_robot(screen, robot)
        draw_hud(screen, robot, bridge, maze)

        pygame.display.flip()

        if headless and (frames is None or frame >= frames):
            running = False

    pygame.quit()
    return path_points


def main():
    maze, robot = build_maze_and_robot()
    bridge = MqttBridge(on_command=command_handler(robot, None)).start()
    bridge.set_map(maze)
    bridge.publish_status(robot)
    print(f"[SIM] maze {maze.width}x{maze.height} | seed={maze.seed} | "
          f"start={maze.start_cell} goal={maze.goal_cell}")
    print(f"[SIM] MQTT broker {config.MQTT_BROKER}:{config.MQTT_PORT}")
    print("[SIM] press ESC to exit")
    run(maze, robot, bridge)


if __name__ == "__main__":
    main()