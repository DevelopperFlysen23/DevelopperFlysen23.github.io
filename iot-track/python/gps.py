"""gps.py - NMEA-0183 sentence parser for the iot-track locator.

Supports the two most common position sentences:
    $GPRMC  Recommended Minimum Specific GNSS Data
    $GPGGA  Global Positioning System Fix Data

The parser extracts latitude, longitude, speed (knots) and fix validity.
A small set of assertions at the bottom documents the expected behaviour.

Usage:
    python gps.py            # runs the built-in checks
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass
class Fix:
    valid: bool
    lat: float
    lon: float
    speed_knots: float
    # GGA only
    altitude: float
    satellites: int


def _to_degrees(value: str, hemi: str) -> float:
    """Convert NMEA ddmm.mmmm (or dddmm.mmmm) to signed decimal degrees."""
    if not value:
        return 0.0
    dot = value.find(".")
    if dot < 0:
        return 0.0
    minutes_start = dot - 2 if dot >= 2 else 0
    degrees = float(value[:minutes_start]) if minutes_start > 0 else 0.0
    minutes = float(value[minutes_start:]) if minutes_start < len(value) else 0.0
    dec = degrees + minutes / 60.0
    if hemi in ("S", "W"):
        dec = -dec
    return dec


def checksum_ok(sentence: str) -> bool:
    """Verify the XOR checksum between '*' and the checksum field."""
    if not sentence.startswith("$"):
        return False
    body, _, check = sentence.partition("*")
    if not check:
        return False
    xor = 0
    for ch in body[1:]:
        xor ^= ord(ch)
    return f"{xor:02X}" == check[:2].upper()


def parse_rmc(sentence: str) -> Fix:
    """Parse a $GPRMC sentence."""
    if not checksum_ok(sentence):
        return Fix(False, 0.0, 0.0, 0.0, 0.0, 0)
    parts = sentence.split("*")[0].split(",")
    # $GPRMC,time,status,lat,N,lon,E,speed,course,date,...  (index 0 is $GPRMC)
    status = parts[2] if len(parts) > 2 else "V"
    lat = _to_degrees(parts[3], parts[4]) if len(parts) > 4 else 0.0
    lon = _to_degrees(parts[5], parts[6]) if len(parts) > 6 else 0.0
    speed = float(parts[7]) if len(parts) > 7 and parts[7] else 0.0
    valid = status == "A"
    return Fix(valid, lat, lon, speed, 0.0, 0)


def parse_gga(sentence: str) -> Fix:
    """Parse a $GPGGA sentence."""
    if not checksum_ok(sentence):
        return Fix(False, 0.0, 0.0, 0.0, 0.0, 0)
    parts = sentence.split("*")[0].split(",")
    lat = _to_degrees(parts[2], parts[3]) if len(parts) > 3 else 0.0
    lon = _to_degrees(parts[4], parts[5]) if len(parts) > 5 else 0.0
    alt = float(parts[9]) if len(parts) > 9 and parts[9] else 0.0
    sats = int(parts[7]) if len(parts) > 7 and parts[7] else 0
    quality = parts[6] if len(parts) > 6 else "0"
    valid = quality not in ("", "0")
    return Fix(valid, lat, lon, 0.0, alt, sats)


def knots_to_kmh(knots: float) -> float:
    return knots * 1.852


def main() -> int:
    rmc = "$GPRMC,123519,A,4807.038,N,01131.000,E,022.4,084.4,230394,,,A*7C"
    gga = "$GPGGA,123519,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,*47"

    fr = parse_rmc(rmc)
    fg = parse_gga(gga)

    # Built-in checks (raise AssertionError on regression).
    assert checksum_ok(rmc) and checksum_ok(gga)
    assert fr.valid and fg.valid
    assert math.isclose(fr.lat, 48.1173, rel_tol=1e-4)
    assert math.isclose(fr.lon, 11.5167, rel_tol=1e-4)
    assert math.isclose(fr.speed_knots, 22.4, rel_tol=1e-6)
    assert math.isclose(knots_to_kmh(fr.speed_knots), 41.4848, rel_tol=1e-4)
    assert fg.satellites == 8
    assert math.isclose(fg.altitude, 545.4, rel_tol=1e-6)

    print("RMC:", fr)
    print("GGA:", fg)
    print("speed km/h:", round(knots_to_kmh(fr.speed_knots), 2))
    print("all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
