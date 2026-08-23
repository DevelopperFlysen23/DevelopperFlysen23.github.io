"""Global configuration for the IoT mobile robot simulation."""

# --------------------------------------------------------------------------
# MQTT / IoT
# --------------------------------------------------------------------------
MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883
MQTT_QOS = 1

ROBOT_ID = "maze-01"

TOPIC_TELEMETRY = f"industrial/robot/{ROBOT_ID}/telemetry"
TOPIC_STATUS = f"industrial/robot/{ROBOT_ID}/status"
TOPIC_CMD = f"industrial/robot/{ROBOT_ID}/cmd"
TOPIC_MAP = f"industrial/robot/{ROBOT_ID}/map"
TOPIC_MAP_GET = f"industrial/robot/{ROBOT_ID}/map/get"

TELEMETRY_INTERVAL = 0.1          # publish position every 100 ms (10 Hz)
MAP_REQUEST_SUFFIX = "GET"

# --------------------------------------------------------------------------
# Maze (tile grid)
# --------------------------------------------------------------------------
MAZE_WIDTH = 16                   # number of cells along X
MAZE_HEIGHT = 12                  # number of cells along Y
MAZE_SEED = 42                    # deterministic layout (same maze every run)
TILE = 28                         # world units per tile

WORLD_W = 2 * MAZE_WIDTH + 1      # tile grid width  (odd)
WORLD_H = 2 * MAZE_HEIGHT + 1     # tile grid height (odd)

# --------------------------------------------------------------------------
# Robot
# --------------------------------------------------------------------------
START_CELL = (0, 0)               # maze-cell coords, top-left corner
ROBOT_RADIUS = 9
ROBOT_SPEED = 140.0               # world units / second
ROBOT_TURN_RATE = 240.0           # degrees / second

SENSOR_ANGLES = {                 # degrees relative to heading
    "front": 0.0,
    "left": -45.0,
    "right": 45.0,
}
SENSOR_MAX_RANGE = 160.0

# Autonomy thresholds (world units)
WALL_FOLLOW_DIST = 44.0           # desired right-wall distance
WALL_CLOSE = 26.0                 # too close to right wall
OBSTACLE_AHEAD = 34.0             # obstacle detected in front
MIN_CLEARANCE = 12.0              # hard safety margin -> full stop

GOAL_RADIUS = 10.0                # arrival threshold around goal center

# --------------------------------------------------------------------------
# Simulation / rendering
# --------------------------------------------------------------------------
FPS = 60
WINDOW_TITLE = "IoT_AUTONOMOUS_ROBOT :: MAZE-01"

# --------------------------------------------------------------------------
# Industrial-green palette (matches portfolio aesthetic)
# --------------------------------------------------------------------------
COL_BG = (8, 10, 8)
COL_GRID = (16, 22, 16)
COL_WALL = (16, 34, 22)
COL_WALL_EDGE = (0, 255, 102)
COL_PATH = (0, 255, 102)
COL_ROBOT_BODY = (13, 20, 15)
COL_ROBOT_HEAD = (255, 85, 0)
COL_GOAL = (255, 204, 0)
COL_SENSOR = (0, 255, 102)
COL_TEXT = (157, 255, 184)
COL_TEXT_DIM = (74, 122, 92)
COL_AMBER = (255, 204, 0)
COL_ORANGE = (255, 85, 0)