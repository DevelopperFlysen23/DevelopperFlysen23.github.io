"""Ladder Logic runtime — a small IEC 61131-3-inspired engine.

Each *rung* is a series of elements (contacts, timers, counters, branches)
ending in an output (coil / timer / counter). A rung is *energized* when its
series path is true; outputs then execute during the same scan.

Instructions:
    XIC(tag)      --] [--  normally-open contact
    XIO(tag)      --]/[--  normally-closed contact
    Branch(p1,p2)          parallel paths (OR)
    OTE(tag)      --( )--  output energize
    OTL(tag)      --(L)--  latch / seal-in
    OTU(tag)      --(U)--  unlatch
    Ton(tag, preset, dn)   TON timer (off-delay reset, preset seconds)
    Ctu(tag, preset, dn)   CTU counter (increments on leading edge)
    CtuReset(tag, dn)      counter reset
"""

import time


class XIC:
    def __init__(self, tag):
        self.tag = tag

    def eval(self, tags):
        return tags[self.tag].raw()

    def label(self):
        return self.tag


class XIO:
    def __init__(self, tag):
        self.tag = tag

    def eval(self, tags):
        return not tags[self.tag].raw()

    def label(self):
        return self.tag


class Branch:
    """Parallel branches: energized if ANY inner path is energized."""

    def __init__(self, *paths):
        self.paths = [list(p) for p in paths]

    def eval(self, tags):
        return any(_eval_path(p, tags) for p in self.paths)

    def label(self):
        return "OR"


def _eval_path(path, tags):
    ok = True
    for el in path:
        if not el.eval(tags):
            ok = False
            break
    return ok


class OTE:
    def __init__(self, tag):
        self.tag = tag

    def execute(self, plc, energized, dt):
        plc.tags[self.tag].set(energized)

    def label(self):
        return self.tag


class OTL:
    def __init__(self, tag):
        self.tag = tag

    def execute(self, plc, energized, dt):
        if energized:
            plc.tags[self.tag].set(True)

    def label(self):
        return self.tag


class OTU:
    def __init__(self, tag):
        self.tag = tag

    def execute(self, plc, energized, dt):
        if energized:
            plc.tags[self.tag].set(False)

    def label(self):
        return self.tag


class Ton:
    """TON: accumulates while energized; DN set when elapsed >= preset."""

    def __init__(self, tag, preset, dn="", tt=""):
        self.tag = tag
        self.preset = preset
        self.dn = dn or tag + "_DN"
        self.tt = tt or tag + "_TT"
        self._elapsed = 0.0

    def execute(self, plc, energized, dt):
        tags = plc.tags
        if energized:
            self._elapsed = min(self.preset, self._elapsed + dt)
        else:
            self._elapsed = 0.0
        tags[self.tag].value = self._elapsed
        tags[self.dn].set(self._elapsed >= self.preset)
        tags[self.tt].set(energized and self._elapsed < self.preset)

    def label(self):
        return self.tag


class Ctu:
    """CTU: leading-edge increment; DN set when acc >= preset."""

    def __init__(self, tag, preset, dn=""):
        self.tag = tag
        self.preset = preset
        self.dn = dn or tag + "_DN"
        self._last = False

    def execute(self, plc, energized, dt):
        tags = plc.tags
        if energized and not self._last and tags[self.tag].value < self.preset:
            tags[self.tag].value += 1
        self._last = energized
        tags[self.dn].set(tags[self.tag].value >= self.preset)

    def label(self):
        return self.tag


class CtuReset:
    def __init__(self, tag, dn=""):
        self.tag = tag
        self.dn = dn or tag + "_DN"

    def execute(self, plc, energized, dt):
        if energized:
            plc.tags[self.tag].value = 0
            plc.tags[self.dn].set(False)

    def label(self):
        return self.tag


class Outputs:
    """Executes several outputs in parallel when the rung is energized."""

    def __init__(self, *outputs):
        self.outputs = list(outputs)

    def execute(self, plc, energized, dt):
        for out in self.outputs:
            out.execute(plc, energized, dt)

    def label(self):
        return "OUTS"


class Rung:
    def __init__(self, name, series, output, comment=""):
        self.name = name
        self.series = list(series)
        self.output = output
        self.comment = comment
        self.energized = False

    def execute(self, plc, dt):
        self.energized = _eval_path(self.series, plc.tags)
        self.output.execute(plc, self.energized, dt)


class PLC:
    """Scan-cycle machine: read inputs -> execute rungs -> expose outputs."""

    def __init__(self, tags, rungs):
        self.tags = tags
        self.rungs = rungs
        self.running = False
        self.scan_us = 0
        self.cycle = 0
        self.elapsed = 0.0

    def set_running(self, on):
        self.running = on
        if not on:
            for t in self.tags.values():
                if t.kind == "O":
                    t.value = False

    def scan(self, dt):
        if not self.running:
            return
        t0 = time.perf_counter()
        for rung in self.rungs:
            rung.execute(self, dt)
        self.scan_us = int((time.perf_counter() - t0) * 1e6)
        self.cycle += 1
        self.elapsed += dt