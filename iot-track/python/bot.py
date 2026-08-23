"""bot.py - Telegram bot backend for the iot-track vehicle locator.

A tracker device reports its GPS position over GSM; this bot exposes
operator commands to query and control the device:

    /locate   -> last known latitude/longitude
    /status   -> position, lock state and battery level
    /lock     -> command the device to lock (immobilise)
    /unlock   -> command the device to unlock

The bot keeps an in-memory view of the device state. In a real deployment
the commands would be forwarded to the tracker over GSM/MQTT; here they
update a shared state object so the logic is fully runnable and testable.

This module is written for the python-telegram-bot v20+ API. It degrades
graceely: if the library is not installed, the command handlers can still
be unit-tested via apply_command().

Usage:
    export TELEGRAM_TOKEN=...
    python bot.py
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone

STATE_PATH = os.environ.get("IOT_TRACK_STATE", "device_state.json")


def load_state(path: str = STATE_PATH) -> dict:
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def save_state(state: dict, path: str = STATE_PATH) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(state, fh, indent=2)


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def locate(state: dict) -> str:
    return (
        f"Last known position: {state['lat']:.5f}, {state['lon']:.5f}\n"
        f"Reported at: {state.get('updated_at', 'unknown')}"
    )


def status(state: dict) -> str:
    lock = "LOCKED" if state.get("locked") else "UNLOCKED"
    batt = state.get("battery", 0)
    return (
        f"Device: {state.get('device_id', 'n/a')}\n"
        f"Position: {state['lat']:.5f}, {state['lon']:.5f}\n"
        f"Lock state: {lock}\n"
        f"Battery: {batt}%"
    )


def lock(state: dict) -> str:
    state["locked"] = True
    state["updated_at"] = _now()
    save_state(state)
    return "Command sent: device LOCKED (immobilised)."


def unlock(state: dict) -> str:
    state["locked"] = False
    state["updated_at"] = _now()
    save_state(state)
    return "Command sent: device UNLOCKED."


def apply_command(state: dict, command: str) -> str:
    """Pure dispatch used by both the bot handlers and the tests."""
    cmd = command.strip().lower()
    if cmd in ("/locate", "locate"):
        return locate(state)
    if cmd in ("/status", "status"):
        return status(state)
    if cmd in ("/lock", "lock"):
        return lock(state)
    if cmd in ("/unlock", "unlock"):
        return unlock(state)
    return "Unknown command. Try /locate, /status, /lock or /unlock."


def main() -> None:
    try:
        from telegram import Update
        from telegram.ext import Application, CommandHandler, ContextTypes
    except ImportError:
        raise SystemExit(
            "python-telegram-bot is required to run the bot. "
            "Install it with: pip install -r requirements.txt"
        )

    token = os.environ.get("TELEGRAM_TOKEN")
    if not token:
        raise SystemExit("Set the TELEGRAM_TOKEN environment variable.")

    async def cmd(update: "Update", context: "ContextTypes.DEFAULT_TYPE") -> None:
        state = load_state()
        reply = apply_command(state, update.message.text)
        await update.message.reply_text(reply)

    app = Application.builder().token(token).build()
    for name in ("locate", "status", "lock", "unlock"):
        app.add_handler(CommandHandler(name, cmd))
    app.run_polling()


if __name__ == "__main__":
    main()
