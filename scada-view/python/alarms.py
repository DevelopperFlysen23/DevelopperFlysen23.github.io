"""Alarm evaluation and routing for SCADA tags.

Each tag is configured with low/low-low, high/high-high thresholds. When a
reading crosses a threshold the corresponding alarm is raised with a severity
and routed through configured handlers (console and an email stub).
"""

import smtplib
from dataclasses import dataclass
from enum import IntEnum
from typing import List, Callable


class Severity(IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class Alarm:
    tag: str
    code: str
    message: str
    severity: Severity
    value: float
    threshold: float


@dataclass
class Threshold:
    low: float = None
    low_low: float = None
    high: float = None
    high_high: float = None


class AlarmManager:
    def __init__(self):
        self.thresholds = {}
        self.handlers: List[Callable[[Alarm], None]] = [self._console_route]
        self.active = set()

    def configure(self, tag, threshold: Threshold):
        self.thresholds[tag] = threshold

    def add_handler(self, handler: Callable[[Alarm], None]):
        self.handlers.append(handler)

    def evaluate(self, tag, value):
        threshold = self.thresholds.get(tag)
        if threshold is None:
            return None

        alarm = None
        if threshold.high_high is not None and value >= threshold.high_high:
            alarm = Alarm(tag, "HH", "High-high limit exceeded", Severity.CRITICAL, value, threshold.high_high)
        elif threshold.high is not None and value >= threshold.high:
            alarm = Alarm(tag, "H", "High limit exceeded", Severity.HIGH, value, threshold.high)
        elif threshold.low_low is not None and value <= threshold.low_low:
            alarm = Alarm(tag, "LL", "Low-low limit exceeded", Severity.CRITICAL, value, threshold.low_low)
        elif threshold.low is not None and value <= threshold.low:
            alarm = Alarm(tag, "L", "Low limit exceeded", Severity.HIGH, value, threshold.low)

        if alarm is not None:
            self.active.add((tag, alarm.code))
            for handler in self.handlers:
                handler(alarm)
        else:
            self.active.discard((tag, "H"))
            self.active.discard((tag, "HH"))
            self.active.discard((tag, "L"))
            self.active.discard((tag, "LL"))
        return alarm

    @staticmethod
    def _console_route(alarm: Alarm):
        print("[ALARM %s] %s: %s (value=%.2f, limit=%.2f)" % (
            alarm.severity.name, alarm.tag, alarm.message, alarm.value, alarm.threshold))

    def email_route(self, smtp_host, smtp_port, sender, recipient):
        def route(alarm: Alarm):
            if alarm.severity < Severity.HIGH:
                return
            msg = (
                "From: %s\r\nTo: %s\r\nSubject: SCADA alarm %s\r\n\r\n"
                "%s value=%.2f limit=%.2f" % (
                    sender, recipient, alarm.code, alarm.message, alarm.value, alarm.threshold)
            )
            try:
                with smtplib.SMTP(smtp_host, smtp_port, timeout=5) as server:
                    server.sendmail(sender, [recipient], msg)
            except Exception as exc:  # stub: log failure, do not raise
                print("email route failed: %s" % exc)
        self.add_handler(route)


if __name__ == "__main__":
    mgr = AlarmManager()
    mgr.configure("tank.level", Threshold(low=5.0, low_low=2.0, high=90.0, high_high=95.0))
    print(mgr.evaluate("tank.level", 96.0))
    print(mgr.evaluate("tank.level", 50.0))
    print("active:", mgr.active)
