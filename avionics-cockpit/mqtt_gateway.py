"""MQTT gateway -- the "connected aircraft / aircraft health monitoring" link.

Publishes filtered flight telemetry and status to a public broker at 10 Hz so a
ground station / maintenance dashboard can monitor the aircraft in real time,
and subscribes to remote commands (demo controls).
"""

import json
import threading
import time

import paho.mqtt.client as mqtt

import config


class MqttGateway:
    def __init__(self, on_command=None):
        self.on_command = on_command
        self.connected = False

        try:
            self.client = mqtt.Client(
                mqtt.CallbackAPIVersion.VERSION2,
                client_id=f"aircraft-{config.AIRCRAFT_ID}-{int(time.time()*1000)}",
            )
        except (AttributeError, TypeError):
            self.client = mqtt.Client(client_id=f"aircraft-{config.AIRCRAFT_ID}")

        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message

    def start(self):
        self.client.connect_async(config.MQTT_BROKER, config.MQTT_PORT, keepalive=60)
        threading.Thread(target=self.client.loop_forever, daemon=True).start()
        return self

    def stop(self):
        try:
            self.client.disconnect()
        except Exception:
            pass

    # ------------------------------------------------------------------
    def _on_connect(self, client, userdata, flags, reason_code, properties=None):
        rc = getattr(reason_code, "value", reason_code)
        self.connected = rc == 0
        if self.connected:
            client.subscribe((config.TOPIC_CMD, config.MQTT_QOS))

    def _on_disconnect(self, client, userdata, flags, reason_code, properties=None):
        self.connected = False

    def _on_message(self, client, userdata, msg):
        if msg.topic != config.TOPIC_CMD:
            return
        try:
            cmd = json.loads(msg.payload.decode("utf-8"))
        except Exception:
            cmd = {"cmd": msg.payload.decode("utf-8", "replace").strip()}
        if self.on_command:
            self.on_command(cmd)

    # ------------------------------------------------------------------
    def publish(self, topic, payload, retain=False):
        if not self.connected:
            return False
        try:
            if isinstance(payload, (dict, list)):
                payload = json.dumps(payload)
            self.client.publish(topic, payload, qos=config.MQTT_QOS, retain=retain)
            return True
        except Exception:
            return False

    def publish_telemetry(self, telemetry):
        return self.publish(config.TOPIC_TELEMETRY, telemetry)

    def publish_status(self, status):
        return self.publish(config.TOPIC_STATUS, status, retain=True)