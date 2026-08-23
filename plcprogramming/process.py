"""Bottling-line process simulation.

Driven by the PLC outputs (MOTOR, PUSHER_A, PUSHER_B) and feeding the PLC
inputs (S1..S3, V1_PRESENT, V_TYPE_A/B). Boxes are spawned at the left,
classified by the vision gate, sorted by two pneumatic pushers into chutes
A and B; type-C (unclassified) boxes are rejected at the belt end. A stuck
box on S2 triggers the PLC jam watchdog.
"""

import random

import config as C


class Process:
    def __init__(self, tags):
        self.tags = tags
        self.boxes = []
        self.pusher = {"A": 0.0, "B": 0.0}
        self.spawn_timer = 1.0
        self.belt = 0.0
        self._reset_edge = False

    # ---------------- helpers ----------------
    def _on_belt(self, box, x0, x1):
        return box["div"] is None and box["x"] >= x0 and box["x"] <= x1

    # ---------------- public controls ----------------
    def stick_box_at_s2(self):
        """Inject a defective (stuck) box on the S2 sensor -> jam demo."""
        self.boxes.append({"x": 460.0, "y": 378, "type": "C", "div": None,
                           "stuck": True, "w": C.BOX_W, "h": C.BOX_H})

    # ---------------- main loop ----------------
    def update(self, dt):
        t = self.tags
        motor = bool(t["MOTOR"].value)
        speed = C.BELT_SPEED if motor else 0.0

        # pusher cylinder motion
        for key, out in (("A", "PUSHER_A"), ("B", "PUSHER_B")):
            if t[out].value:
                self.pusher[key] = min(1.0, self.pusher[key] + dt / C.PUSHER_EXTEND_TIME)
            else:
                self.pusher[key] = max(0.0, self.pusher[key] - dt / C.PUSHER_RETRACT_TIME)

        # reset edge -> remove stuck boxes (operator clears the jam)
        reset = bool(t["RESET_PB"].value)
        if reset and not self._reset_edge:
            self.boxes = [b for b in self.boxes if not b.get("stuck")]
        self._reset_edge = reset

        # belt stripes for the animation
        if motor:
            self.belt = (self.belt + speed * dt) % 40

        # move boxes
        keep = []
        for b in self.boxes:
            if b["div"] is None:
                if not b.get("stuck"):
                    b["x"] += speed * dt
                if b["x"] > 840:                       # rejected at belt end
                    continue
                keep.append(b)
            elif b["div"] == "A":
                b["y"] -= 150.0 * dt
                if b["y"] > 150:
                    keep.append(b)
            elif b["div"] == "B":
                b["y"] += 150.0 * dt
                if b["y"] < 520:
                    keep.append(b)
        self.boxes = keep

        # diverting: a fully-extended pusher lifts/pushes a box in its zone
        for b in self.boxes:
            if b["div"] is not None or b.get("stuck"):
                continue
            if self.pusher["A"] >= 0.85 and 495 <= b["x"] <= 555:
                b["div"] = "A"
            elif self.pusher["B"] >= 0.85 and 690 <= b["x"] <= 750:
                b["div"] = "B"

        # spawning (only while the line is fed / motor running)
        if motor:
            self.spawn_timer -= dt
            if self.spawn_timer <= 0:
                self.spawn_timer = random.uniform(C.SPAWN_MIN, C.SPAWN_MAX)
                r = random.random()
                btype = "A" if r < C.TYPE_A_PROB else "B"
                if random.random() < 0.07:
                    btype = "C"
                self.boxes.append({"x": 8.0, "y": 378, "type": btype,
                                   "div": None, "stuck": False,
                                   "w": C.BOX_W, "h": C.BOX_H})

        # ---------------- input scan ----------------
        F = C.FAC
        t["S1"].set(any(self._on_belt(b, F["entry"][0], F["entry"][0] + F["entry"][2])
                        for b in self.boxes))
        t["S2"].set(any(self._on_belt(b, F["s2"][0], F["s2"][0] + F["s2"][2])
                        for b in self.boxes))
        t["S3"].set(any(self._on_belt(b, F["s3"][0], F["s3"][0] + F["s3"][2])
                        for b in self.boxes))
        vx0 = F["vision"][0]
        vx1 = F["vision"][0] + F["vision"][2]
        at_v = [b for b in self.boxes if self._on_belt(b, vx0, vx1)]
        t["V1_PRESENT"].set(bool(at_v))
        t["V_TYPE_A"].set(any(b["type"] == "A" for b in at_v))
        t["V_TYPE_B"].set(any(b["type"] == "B" for b in at_v))