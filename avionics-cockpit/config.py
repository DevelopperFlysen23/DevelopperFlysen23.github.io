"""Global configuration for the IoT Glass-Cockpit (EFIS) avionics project."""

# --------------------------------------------------------------------------
# MQTT / IoT (Aircraft Health Monitoring gateway)
# --------------------------------------------------------------------------
MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883
MQTT_QOS = 1

AIRCRAFT_ID = "AC-001"

TOPIC_TELEMETRY = f"aerodata/aircraft/{AIRCRAFT_ID}/telemetry"
TOPIC_STATUS = f"aerodata/aircraft/{AIRCRAFT_ID}/status"
TOPIC_CMD = f"aerodata/aircraft/{AIRCRAFT_ID}/cmd"

TELEMETRY_INTERVAL = 0.1           # publish every 100 ms (10 Hz)

# --------------------------------------------------------------------------
# Flight-data source
# --------------------------------------------------------------------------
# True  = ingest X-Plane / FlightGear UDP frames (external simulator).
# False = use the built-in synthetic 6-DOF flight model (no hardware needed).
USE_UDP_SOURCE = False
UDP_HOST = "127.0.0.1"
UDP_PORT = 49003                   # X-Plane "DATA OUTPUT" default port
FG_UDP_PORT = 5501                 # FlightGear generic protocol

# --------------------------------------------------------------------------
# Initial flight conditions
# --------------------------------------------------------------------------
INIT_ALTITUDE_FT = 3200.0
INIT_SPEED_KT = 185.0
INIT_HEADING_DEG = 0.0             # north
INIT_PITCH_DEG = 2.0
INIT_ROLL_DEG = 0.0
INIT_VSI_FPM = 0.0

STALL_SPEED_KT = 95.0              # below this speed -> STALL / PULL UP alert

# --------------------------------------------------------------------------
# Simulation / rendering
# --------------------------------------------------------------------------
FPS = 60
PFD_W, PFD_H = 920, 720            # primary flight display size
VIEW3D_W, VIEW3D_H = 540, 720      # exterior 3D camera size
WIN_W = PFD_W + VIEW3D_W
WIN_H = PFD_H

# --------------------------------------------------------------------------
# EFIS colour palette (dark glass-cockpit symbology)
# --------------------------------------------------------------------------
BLACK = (2, 6, 10)
PANEL = (6, 12, 18)
SKY = (34, 78, 165)
GROUND = (112, 74, 30)
HORIZON = (255, 255, 255)
GREEN = (0, 255, 90)
CYAN = (0, 220, 255)
WHITE = (235, 240, 245)
AMBER = (255, 170, 0)
RED = (255, 40, 40)
GREY = (90, 110, 120)
DIM = (60, 80, 95)
YELLOW = (255, 210, 0)
PFD_BG = (3, 8, 14)