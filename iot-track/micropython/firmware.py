# firmware.py - ESP32-style tracker firmware (MicroPython).
#
# Reads NMEA sentences from a UART-connected GPS module, publishes the
# position over MQTT, and reacts to lock/unlock commands delivered through
# an MQTT subscription. Intended to run on a device such as an ESP32 with a
# SIM800L (GSM) or WiFi transport. Pseudo-real: import names match the
# MicroPython ports (machine, network, umqtt) but the file is kept readable
# and runnable in spirit on CPython by guarding the hardware imports.

import time
import json

try:
    from machine import UART, Pin
    from umqtt.simple import MQTTClient
    HARDWARE = True
except ImportError:
    HARDWARE = False


BROKER = "broker.example.org"
TOPIC_PUB = b"tracker/TRK-ESP32-0001/loc"
TOPIC_SUB = b"tracker/TRK-ESP32-0001/cmd"
DEVICE_ID = "TRK-ESP32-0001"


class GpsReader:
    """Yield parsed RMC fixes from a UART stream."""

    def __init__(self, uart):
        self.uart = uart

    @staticmethod
    def _to_degrees(value, hemi):
        if not value:
            return 0.0
        dot = value.find(".")
        mstart = max(dot - 2, 0)
        deg = float(value[:mstart]) if mstart > 0 else 0.0
        minutes = float(value[mstart:]) if mstart < len(value) else 0.0
        dec = deg + minutes / 60.0
        if hemi in ("S", "W"):
            dec = -dec
        return dec

    def read_fix(self):
        if not HARDWARE:
            return None
        line = self.uart.readline()
        if not line or not line.startswith(b"$GPRMC"):
            return None
        parts = line.decode("ascii").split("*")[0].split(",")
        status = parts[2]
        lat = self._to_degrees(parts[3], parts[4])
        lon = self._to_degrees(parts[5], parts[6])
        speed = float(parts[7]) if parts[7] else 0.0
        return {"valid": status == "A", "lat": lat, "lon": lon, "speed": speed}


class Device:
    def __init__(self):
        self.locked = False
        self.battery = 100

    def handle_command(self, payload):
        cmd = payload.decode("utf-8").strip().lower()
        if cmd == "lock":
            self.locked = True
            return "LOCKED"
        if cmd == "unlock":
            self.locked = False
            return "UNLOCKED"
        return "UNKNOWN"


def main():
    device = Device()
    if HARDWARE:
        uart = UART(2, baudrate=9600, tx=17, rx=16)
        gps = GpsReader(uart)
        client = MQTTClient(DEVICE_ID, BROKER)
        client.set_callback(lambda topic, msg: device.handle_command(msg))
        client.connect()
        client.subscribe(TOPIC_SUB)
    else:
        gps = GpsReader(None)
        client = None

    while True:
        fix = gps.read_fix()
        if fix and fix.get("valid"):
            report = {
                "device_id": DEVICE_ID,
                "lat": fix["lat"],
                "lon": fix["lon"],
                "locked": device.locked,
                "battery": device.battery,
            }
            if client:
                client.publish(TOPIC_PUB, json.dumps(report))
                client.check_msg()
        time.sleep(1)


if __name__ == "__main__":
    main()
