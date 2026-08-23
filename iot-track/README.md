# iot-track

A Telegram-based vehicle locator. A tracker device reports its GPS position
over GSM (or WiFi) and a Telegram bot lets an operator query the vehicle and
send lock/unlock commands. This repository contains the existing browser
frontend (index.html, css/, js/) plus backend and firmware components that
implement the locator end to end.

## Architecture

```
Tracker (ESP32 + GPS + GSM)
    |  NMEA-0183 (UART)            MQTT / GSM
    v                                     v
firmware.py  --->  broker  --->  bot.py (Telegram)  --->  operator
                         ^                          |
                         |        /locate /status   |
                         +-------- /lock /unlock ---+
```

* The device firmware parses NMEA sentences and publishes position reports.
* The Telegram bot maintains an in-memory device state and answers commands.

## Bot commands

| Command   | Description                                          |
|-----------|------------------------------------------------------|
| `/locate` | Replies with the last known latitude and longitude.  |
| `/status` | Replies with position, lock state and battery level. |
| `/lock`   | Commands the device to lock (immobilise).            |
| `/unlock` | Commands the device to unlock.                       |

Run the bot:

```
cd python
pip install -r requirements.txt
export TELEGRAM_TOKEN=your_token
export IOT_TRACK_STATE=device_state.json
python bot.py
```

The command logic is also usable without Telegram via `apply_command()`,
which makes the handlers straightforward to unit test.

## GPS parsing

`python/gps.py` parses `$GPRMC` and `$GPGGA` sentences, converts NMEA
ddmm.mmmm coordinates to decimal degrees, validates the XOR checksum and
converts knots to km/h. Run the self-checks:

```
python gps.py
```

`cpp/nmea_parser.cpp` is a standard-library-only C++ equivalent that parses
`$GPRMC`. Build and run:

```
g++ -std=c++17 -O2 -o nmea_parser nmea_parser.cpp
./nmea_parser
```

## Firmware

`micropython/firmware.py` targets an ESP32-class board: it reads NMEA from a
UART GPS, publishes over MQTT and subscribes to a command topic for
lock/unlock. Hardware imports are guarded so the file imports cleanly on a
desktop interpreter for inspection.

## Repository layout

```
iot-track/
  python/         bot.py, gps.py, requirements.txt, device_state.json
  cpp/            nmea_parser.cpp
  micropython/    firmware.py
  index.html      existing frontend
  css/ js/        existing frontend assets
```

## License

MIT - see LICENSE.
