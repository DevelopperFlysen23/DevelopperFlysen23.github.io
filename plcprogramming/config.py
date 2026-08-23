"""PLC-PROGRAMMING :: configuration (broker, layout, scan, palette)."""

# ---------------- MQTT ----------------
BROKER = "broker.hivemq.com"
PORT = 1883
BASE_TOPIC = "plc/factory-01"
TOPIC_TAGS = BASE_TOPIC + "/tags"
TOPIC_STATUS = BASE_TOPIC + "/status"
TOPIC_CMD = BASE_TOPIC + "/cmd"

CLIENT_ID = "plc-factory-01"
MQTT_INTERVAL = 0.1          # telemetry publish period (s) -> 10 Hz

# ---------------- PLC ----------------
SCAN_INTERVAL = 0.01         # PLC scan cycle = 100 Hz
JAM_TIMER_PRESET = 3.0       # s before a jam is declared on S2
PUSHER_EXTEND_TIME = 0.55
PUSHER_RETRACT_TIME = 0.9

# ---------------- PROCESS ----------------
BELT_SPEED = 62.0            # px/s when motor is running
SPAWN_MIN, SPAWN_MAX = 0.9, 1.5
BOX_W, BOX_H = 20, 18
TYPE_A_PROB = 0.62
STUCK_POS = 0.0              # used by jam simulation (no-op anchor)

# ---------------- LAYOUT ----------------
LADDER_W, FACTORY_W = 680, 880
WIN_W = LADDER_W + FACTORY_W
HDR_H, TAG_H = 40, 150
BODY_H = 690
WIN_H = HDR_H + BODY_H + TAG_H
FPS = 60

# ---------------- HMI PALETTE ----------------
BG = (6, 10, 15)
PANEL = (10, 17, 24)
GRID = (22, 33, 44)
WHITE = (234, 240, 245)
GREEN = (0, 255, 90)
AMBER = (255, 170, 0)
RED = (255, 40, 40)
CYAN = (0, 220, 255)
DIM = (90, 110, 120)
WARN = (255, 120, 0)
OK = (0, 200, 90)

# factory geometry (absolute pixels)
FAC = dict(
    belt=(80, 380, 800, 34),          # conveyor rect (x, y, w, h)
    speed=62.0,
    entry=(150, 310, 40, 60),         # entry sensor zone (x, y, w, h)
    vision=(320, 300, 44, 80),        # vision sensor zone
    p1=(490, 150, 60, 160),           # pusher A zone (above belt, diverts up)
    p2=(700, 390, 60, 160),           # pusher B zone (below belt, diverts down)
    s2=(455, 300, 40, 60),            # sensor before pusher A
    s3=(665, 300, 40, 60),            # sensor before pusher B
)