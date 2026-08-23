"""MQTT bridge: publish tag table + status at 10 Hz, subscribe to commands.

Commands (topic plC factory-01/cmd):
    {"cmd":"start"|"stop"|"reset"|"estop"|"jam"}
    {"cmd":"force",  "force":  {"S2": true}}
    {"cmd":"unforce","unforce":["S2"]}
"""

import json
import threading
import time

import paho.mqtt.client as mqtt

import config as C


class MqttGateway:
    def __init__(self, plc, process, on_command=None):
        self.plc = plc
        self.process = process
        self.on_command = on_command or (lambda c: None)
        self.connected = False
        self.client = mqtt.Client(client_id=C.CLIENT_ID, protocol=mqtt.MQTTv311)
        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message
        self.client.on_disconnect = lambda c, d, r, rc: setattr(self, "connected", False)

    def _on_connect(self, client, userdata, flags, rc):
        self.connected = rc == 0
        if self.connected:
            client.subscribe(C.TOPIC_CMD, qos=1)

    def _on_message(self, client, userdata, msg):
        try:
            payload = json.loads(msg.payload.decode())
        except Exception:
            return
        self.on_command(payload)

    # ---------------- publish ----------------
    def publish_tags(self):
        tags = {k: t.value for k, t in self.plc.tags.items()}
        force = {k: t.forced for k, t in self.plc.tags.items() if t.forced}
        msg = {
            "tags": tags,
            "rungs": {r.name: r.energized for r in self.plc.rungs},
            "scan_us": self.plc.scan_us,
            "cycle": self.plc.cycle,
            "running": self.plc.running,
        }
        if force:
            msg["forced"] = force
        self.client.publish(C.TOPIC_TAGS, json.dumps(msg), qos=0)

    def publish_status(self):
        msg = {
            "state": "RUN" if self.plc.running else "STOP",
            "scan_us": self.plc.scan_us,
            "cycle": self.plc.cycle,
            "alarm": bool(self.plc.tags["ALARM_JAM"].value),
            "products_A": int(self.plc.tags["CTU_A"].value),
            "products_B": int(self.plc.tags["CTU_B"].value),
            "line_speed": int(C.BELT_SPEED if self.plc.tags["MOTOR"].value else 0),
            "link": "UP",
        }
        self.client.publish(C.TOPIC_STATUS, json.dumps(msg), qos=0)

    # ---------------- lifecycle ----------------
    def start(self):
        t = threading.Thread(target=self.client.loop_forever, daemon=True)
        t.start()
        try:
            self.client.connect(C.BROKER, C.PORT, keepalive=30)
        except Exception:
            self.connected = False
        return self

    def stop(self):
        try:
            self.client.disconnect()
        except Exception:
            pass