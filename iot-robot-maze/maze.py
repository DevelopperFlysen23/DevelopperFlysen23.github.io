"""Maze generation and world-space helpers.

Generates a deterministic "perfect" maze with a recursive backtracker so that
every corridor is reachable from every other corridor -- this is what makes the
autonomous wall-following behaviour guaranteed to reach the goal.
"""

import random
from collections import deque

import config


class Maze:
    def __init__(self, width=config.MAZE_WIDTH, height=config.MAZE_HEIGHT,
                 seed=config.MAZE_SEED):
        self.width = width
        self.height = height
        self.seed = seed
        # Grid of tiles: 1 = wall, 0 = corridor.
        self.grid = self._generate(width, height, seed)
        self.tiles_w = len(self.grid[0])   # WORLD_W
        self.tiles_h = len(self.grid)      # WORLD_H

        self.start_cell = config.START_CELL
        self.goal_cell = self._farthest_cell(self.start_cell)
        self.start_world = self.cell_to_world(*self.start_cell)
        self.goal_world = self.cell_to_world(*self.goal_cell)

    # ------------------------------------------------------------------
    @staticmethod
    def _generate(width, height, seed):
        rng = random.Random(seed)
        gw, gh = 2 * width + 1, 2 * height + 1
        grid = [[1] * gw for _ in range(gh)]
        grid[1][1] = 0

        stack = [(0, 0)]
        visited = {(0, 0)}
        while stack:
            cx, cy = stack[-1]
            options = []
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = cx + dx, cy + dy
                if 0 <= nx < width and 0 <= ny < height and (nx, ny) not in visited:
                    options.append((nx, ny))
            if not options:
                stack.pop()
                continue
            nx, ny = rng.choice(options)
            dx, dy = nx - cx, ny - cy
            visited.add((nx, ny))
            grid[2 * cy + 1 + dy][2 * cx + 1 + dx] = 0   # carve corridor
            grid[2 * ny + 1][2 * nx + 1] = 0             # carve new cell
            stack.append((nx, ny))
        return grid

    # ------------------------------------------------------------------
    def _farthest_cell(self, start):
        """Pick the maze cell farthest from start (BFS) as the goal."""
        start = (start[0], start[1])
        dist = {start: 0}
        q = deque([start])
        while q:
            cx, cy = q.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (cx + dx, cy + dy)
                if n not in dist and 0 <= n[0] < self.width and 0 <= n[1] < self.height:
                    if self.grid[2 * n[1] + 1][2 * n[0] + 1] == 0:
                        dist[n] = dist[(cx, cy)] + 1
                        q.append(n)
        return max(dist, key=dist.get)

    # ------------------------------------------------------------------
    def is_wall_tile(self, tx, ty):
        if tx < 0 or ty < 0 or tx >= self.tiles_w or ty >= self.tiles_h:
            return True
        return self.grid[ty][tx] == 1

    def is_wall_at(self, wx, wy):
        """True if the world point (wx, wy) is inside a wall block."""
        tx = int(wx // config.TILE)
        ty = int(wy // config.TILE)
        return self.is_wall_tile(tx, ty)

    def cell_to_world(self, cx, cy):
        """Center of a maze cell in world coordinates."""
        tx, ty = 2 * cx + 1, 2 * cy + 1
        return (tx + 0.5) * config.TILE, (ty + 0.5) * config.TILE

    def world_to_cell(self, wx, wy):
        tx = int(wx // config.TILE)
        ty = int(wy // config.TILE)
        return (tx - 1) // 2, (ty - 1) // 2

    # ------------------------------------------------------------------
    def raycast(self, x, y, angle_deg, max_range):
        """Distance to the first wall hit along a ray, in world units."""
        import math
        rad = math.radians(angle_deg)
        dx = math.cos(rad)
        dy = math.sin(rad)
        step = 1.5
        d = 0.0
        cx, cy = x, y
        while d < max_range:
            cx += dx * step
            cy += dy * step
            d += step
            if self.is_wall_at(cx, cy):
                return d
        return max_range

    # ------------------------------------------------------------------
    def export(self):
        """Plain-data map used for MQTT publish + dashboard rendering."""
        return {
            "width": self.width,
            "height": self.height,
            "tile": config.TILE,
            "grid": ["".join("1" if v else "0" for v in row) for row in self.grid],
            "start": [self.start_world[0], self.start_world[1]],
            "goal": [self.goal_world[0], self.goal_world[1]],
        }