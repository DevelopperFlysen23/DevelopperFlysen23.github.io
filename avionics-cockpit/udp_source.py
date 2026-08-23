"""Aeronautical UDP ingestion -- X-Plane / FlightGear compatible.

Optional module that receives raw aircraft data from an external flight
simulator over UDP so the PFD can run against a real sim source.

* X-Plane: data output port (default 49003), "DATAX" frames.
* FlightGear: generic protocol port (default 5501), space-separated fields in
  the order defined by FLIGHTGEAR_FIELDS below.

When no external simulator is running the project falls back to the built-in
synthetic flight model (see aircraft.py), so the whole stack still runs 100%
on the PC.
"""

import math
import socket
import struct
import threading

import config


FLIGHTGEAR_FIELDS = [
    "airspeed-kt", "groundspeed-kt", "altitude-ft", "heading-deg",
    "pitch-deg", "roll-deg", "vertical-speed-fpm", "g-force",
]


class UdpSource:
    def __init__(self, host=config.UDP_HOST, port=None):
        self.port = port or config.UDP_PORT
        self.sock = None
        self._latest = None
        self._running = False
        self._thread = None

    # ------------------------------------------------------------------
    def start(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind((config.UDP_HOST, self.port))
        self.sock.settimeout(1.0)
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        return self

    def stop(self):
        self._running = False
        if self.sock:
            self.sock.close()

    def latest(self):
        return self._latest

    # ------------------------------------------------------------------
    def _loop(self):
        while self._running:
            try:
                data, _ = self.sock.recvfrom(2048)
                frame = self._parse(data)
                if frame:
                    self._latest = frame
            except socket.timeout:
                continue
            except OSError:
                break

    def _parse(self, data):
        """Try FlightGear generic protocol first, then X-Plane DATAX."""
        try:
            txt = data.decode("utf-8").strip()
            parts = txt.split()
            if len(parts) >= len(FLIGHTGEAR_FIELDS):
                try:
                    vals = [float(p) for p in parts[:len(FLIGHTGEAR_FIELDS)]]
                    keys = FLIGHTGEAR_FIELDS
                except ValueError:
                    raise ValueError("not numeric")
                return {k: v for k, v in zip(keys, vals)}
        except Exception:
            pass

        try:
            # X-Plane DATAX: 9 ints (header) + 8 doubles per row, 3 rows minimum
            header = struct.unpack_from(">9i", data, 0)
            vals = {}
            for row in range(header[1]):
                off = 36 + row * 64
                if off + 64 > len(data):
                    break
                rec = struct.unpack_from(">8d", data, off)
                idx = int(rec[0])
                mapping = {3: "airspeed_kt", 4: "altitude_ft", 17: "pitch_deg",
                           18: "roll_deg", 16: "heading_deg", 18: "roll_deg"}
                key = {3: "airspeed_kt", 4: "altitude_ft", 17: "pitch_deg",
                       18: "roll_deg", 16: "heading_deg"}.get(idx)
                if key:
                    vals[key] = rec[1]
            if vals:
                return vals
        except (struct.error, IndexError):
            pass
        return None


def map_to_state(udp_data):
    """Convert an ingested frame into the state dict expected by the filters."""
    if udp_data is None:
        return None
    s = {}
    for src, dst in [("airspeed_kt", "airspeed_kt"), ("airspeed-kt", "airspeed_kt"),
                     ("altitude_ft", "altitude_ft"), ("altitude-ft", "altitude_ft"),
                     ("pitch_deg", "pitch_deg"), ("pitch-deg", "pitch_deg"),
                     ("roll_deg", "roll_deg"), ("roll-deg", "roll_deg"),
                     ("heading_deg", "heading_deg"), ("heading-deg", "heading_deg"),
                     ("vertical-speed-fpm", "vsi_fpm")]:
        if src in udp_data:
            s[dst] = float(udp_data[src])
    return s or None