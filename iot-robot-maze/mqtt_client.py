"""MQTT client bridge.

Publishes the robot telemetry/status/map to a public broker and subscribes to
remote command topics, so the web dashboard can monitor and control the robot
from anywhere.
"""

import json
import threading
import time

import paho.mqtt.client as mqtt

import config


class MqttBridge:
    map_payload = None

    def __init__(self, on_command=None):
        self.on_command = on_command   # callback(parsed_cmd_dict)
        self.connected = False
        self.last_publish_ok = None

        try:
            self.client = mqtt.Client(
                mqtt.CallbackAPIVersion.VERSION2,
                client_id=f"robot-{config.ROBOT_ID}-{int(time.time()*1000)}",
            )
        except (AttributeError, TypeError):
            self.client = mqtt.Client(client_id=f"robot-{config.ROBOT_ID}")

        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message
        self._thread = None

    # ------------------------------------------------------------------
    def start(self):
        self.client.connect_async(config.MQTT_BROKER, config.MQTT_PORT, keepalive=60)
        self._thread = threading.Thread(target=self.client.loop_forever, daemon=True)
        self._thread.start()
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
            client.subscribe([(config.TOPIC_CMD, config.MQTT_QOS),
                              (config.TOPIC_MAP_GET, config.MQTT_QOS)])

    def _on_disconnect(self, client, userdata, flags, reason_code, properties=None):
        self.connected = False

    def _on_message(self, client, userdata, msg):
        topic = msg.topic
        try:
            payload = msg.payload.decode("utf-8")
        except Exception:
            return

        if topic == config.TOPIC_CMD:
            try:
                cmd = json.loads(payload)
            except json.JSONDecodeError:
                cmd = {"cmd": payload.strip()}
            if self.on_command:
                self.on_command(cmd)
        elif topic == config.TOPIC_MAP_GET:
            self.publish(config.TOPIC_MAP, self.map_payload, retain=True)

    # ------------------------------------------------------------------
    def publish(self, topic, payload, retain=False):
        if not self.connected:
            self.last_publish_ok = False
            return False
        try:
            if isinstance(payload, (dict, list)):
                payload = json.dumps(payload)
            info = self.client.publish(topic, payload, qos=config.MQTT_QOS, retain=retain)
            self.last_publish_ok = True
            return info.rc == mqtt.MQTT_ERR_SUCCESS
        except Exception:
            self.last_publish_ok = False
            return False

    def publish_telemetry(self, robot):
        return self.publish(config.TOPIC_TELEMETRY, robot.telemetry())

    def publish_status(self, robot):
        return self.publish(config.TOPIC_STATUS, robot.status(), retain=True)

    def set_map(self, maze):
        MqttBridge.map_payload = maze.export()
        self.publish(config.TOPIC_MAP, self.map_payload, retain=True)