"""Primary Flight Display (PFD) rendering -- glass-cockpit EFIS.

Draws a full PFD at 60 FPS: 3D-projected artificial horizon (sky/ground rotated
by roll and translated by pitch), pitch ladder, bank/roll scale, slip indicator,
airspeed tape with colour arcs, altitude tape + baro, vertical speed indicator,
heading tape, mode annunciator and stall / pull-up warnings.
"""

import math

import pygame

import config as C


class PFD:
    def __init__(self, width=C.PFD_W, height=C.PFD_H):
        self.W = width
        self.H = height
        self.font = {
            "xs": pygame.font.SysFont("consolas", 12),
            "sm": pygame.font.SysFont("consolas", 15),
            "md": pygame.font.SysFont("consolas", 20, bold=True),
            "lg": pygame.font.SysFont("consolas", 30, bold=True),
            "xl": pygame.font.SysFont("consolas", 46, bold=True),
        }

        # attitude instrument geometry
        self.cx = 470
        self.cy = 330
        self.R = 165
        self.px_per_deg = 3.4
        self._mask = self._make_mask(self.R * 2 + 40, self.R)

    @staticmethod
    def _make_mask(size, radius):
        m = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(m, (255, 255, 255, 255), (size // 2, size // 2), radius)
        return m

    # ------------------------------------------------------------------
    def render(self, surf, d):
        self._bg(surf)
        self._airspeed(surf, d)
        self._altitude(surf, d)
        self._vsi(surf, d)
        self._attitude(surf, d)
        self._heading_tape(surf, d)
        self._annunciators(surf, d)
        self._warnings(surf, d)

    # ------------------------------------------------------------------
    def _bg(self, surf):
        surf.fill(C.PFD_BG)
        pygame.draw.rect(surf, C.PANEL, (0, 0, self.W, 34))          # top strip
        pygame.draw.rect(surf, C.PANEL, (0, self.H - 96, self.W, 96))  # bottom strip
        pygame.draw.line(surf, C.DIM, (0, 34), (self.W, 34), 1)
        pygame.draw.line(surf, C.DIM, (0, self.H - 96), (self.W, self.H - 96), 1)

    # ------------------------------------------------------------------
    # ATTITUDE INDICATOR
    # ------------------------------------------------------------------
    def _attitude(self, surf, d):
        roll = d["roll_deg"]
        pitch = d["pitch_deg"]
        S = self.R * 2 + 40
        half = S // 2
        yh = half + pitch * self.px_per_deg          # horizon line (image frame)

        ov = pygame.Surface((S, S), pygame.SRCALPHA)
        pygame.draw.rect(ov, C.SKY, (0, 0, S, max(0, int(yh))))
        pygame.draw.rect(ov, C.GROUND, (0, max(0, int(yh)), S, S - max(0, int(yh))))
        pygame.draw.line(ov, C.HORIZON, (0, int(yh)), (S, int(yh)), 3)

        # pitch ladder (moves + rotates with the horizon)
        for p in range(-30, 31, 5):
            y = int(yh - p * self.px_per_deg)
            if y < 0 or y > S:
                continue
            if p % 10 == 0:
                pygame.draw.line(ov, C.WHITE, (half - 20, y), (half + 20, y), 2)
                lbl = self.font["sm"].render(str(abs(p)), True, C.WHITE)
                ov.blit(lbl, (half + 26, y - 9))
                if p != 0:
                    ov.blit(lbl, (half - 26 - lbl.get_width(), y - 9))
            else:
                pygame.draw.line(ov, C.WHITE, (half - 10, y), (half + 10, y), 1)

        # circular clip + rotate
        ov.blit(self._mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        rot = pygame.transform.rotate(ov, -roll)
        surf.blit(rot, (self.cx - rot.get_width() // 2, self.cy - rot.get_height() // 2))

        # bezel ring
        pygame.draw.circle(surf, C.BLACK, (self.cx, self.cy), self.R, 3)
        pygame.draw.circle(surf, C.DIM, (self.cx, self.cy), self.R + 4, 1)

        self._bank_scale(surf, roll)
        self._slip(surf, d.get("slip", 0.0))
        self._aircraft_symbol(surf)

    def _bank_scale(self, surf, roll):
        cx, cy, R = self.cx, self.cy, self.R
        top = (cx, cy - R + 1)
        pygame.draw.polygon(surf, C.WHITE,
                            [(top[0] - 7, top[1] + 9), (top[0], top[1]), (top[0] + 7, top[1] + 9)])
        for ang in range(-60, 61, 10):
            if ang == 0:
                continue
            a = math.radians(ang)
            r1, r2 = R - 16, R - 8
            p1 = (cx + math.sin(a) * r1, cy - math.cos(a) * r1)
            p2 = (cx + math.sin(a) * r2, cy - math.cos(a) * r2)
            w = 3 if ang % 30 == 0 else 2
            pygame.draw.line(surf, C.WHITE, p1, p2, w)
        # rotating "sky pointer"
        a = math.radians(roll)
        pr = (cx + math.sin(a) * (R - 14), cy - math.cos(a) * (R - 14))
        pygame.draw.polygon(surf, C.AMBER, [
            (pr[0], pr[1] - 8), (pr[0] - 6, pr[1] + 4), (pr[0] + 6, pr[1] + 4)])

    def _slip(self, surf, slip):
        cx, cy, R = self.cx, self.cy, self.R
        by = cy + int(R * 0.68)
        pygame.draw.arc(surf, C.WHITE,
                        (cx - 40, by - 12, 80, 24), 0, math.pi, 1)
        bx = cx + int(slip * 32)
        pygame.draw.circle(surf, C.WHITE, (bx, by), 6)
        pygame.draw.circle(surf, C.BLACK, (bx, by), 6, 1)

    def _aircraft_symbol(self, surf):
        cx, cy = self.cx, self.cy
        pygame.draw.line(surf, C.YELLOW, (cx - 42, cy), (cx - 10, cy), 3)
        pygame.draw.line(surf, C.YELLOW, (cx + 42, cy), (cx + 10, cy), 3)
        pygame.draw.line(surf, C.YELLOW, (cx - 8, cy - 12), (cx - 8, cy + 12), 2)
        pygame.draw.line(surf, C.YELLOW, (cx + 8, cy - 12), (cx + 8, cy + 12), 2)
        pygame.draw.polygon(surf, C.YELLOW, [(cx, cy), (cx + 9, cy), (cx, cy + 9), (cx - 9, cy)])
        pygame.draw.line(surf, C.YELLOW, (cx - 9, cy - 16), (cx + 9, cy - 16), 2)

    # ------------------------------------------------------------------
    # AIRSPEED TAPE
    # ------------------------------------------------------------------
    def _airspeed(self, surf, d):
        x, w = 64, 96
        y0, y1 = 118, 540
        ctr = (y0 + y1) // 2
        px_kt = 3.2
        spd = d["airspeed_kt"]

        # coloured speed range arcs (behind the tape)
        arcs = [(40, 68, C.WHITE), (68, 122, C.GREEN), (122, 140, C.YELLOW), (140, 170, C.RED)]
        for lo, hi, col in arcs:
            a = ctr + (spd - lo) * px_kt
            b = ctr + (spd - hi) * px_kt
            top, bot = min(a, b), max(a, b)
            top = max(top, y0); bot = min(bot, y1)
            if bot > top:
                pygame.draw.rect(surf, col, (x, top, w - 22, bot - top))

        # ticks + labels (moves with speed)
        start = int(spd // 5 * 5)
        for v in range(start - 70, start + 71, 5):
            y = ctr + (spd - v) * px_kt
            if y < y0 or y > y1:
                continue
            if v % 20 == 0:
                pygame.draw.line(surf, C.WHITE, (x + w - 40, y), (x + w - 12, y), 2)
                lbl = self.font["sm"].render(str(int(v)), True, C.WHITE)
                surf.blit(lbl, (x + 6, y - 8))
            elif v % 10 == 0:
                pygame.draw.line(surf, C.WHITE, (x + w - 34, y), (x + w - 12, y), 1)
            else:
                pygame.draw.line(surf, C.DIM, (x + w - 26, y), (x + w - 12, y), 1)

        # value box
        box = pygame.Rect(x, ctr - 16, w, 32)
        pygame.draw.rect(surf, C.BLACK, box)
        pygame.draw.rect(surf, C.WHITE, box, 2)
        txt = self.font["lg"].render(f"{int(spd)}", True, C.WHITE)
        surf.blit(txt, (x + w - 40 - txt.get_width() // 2, ctr - 17))

    # ------------------------------------------------------------------
    # ALTITUDE TAPE
    # ------------------------------------------------------------------
    def _altitude(self, surf, d):
        x, w = 700, 96
        y0, y1 = 118, 540
        ctr = (y0 + y1) // 2
        px_ft = 0.24
        alt = d["altitude_ft"]

        start = int(alt // 100 * 100)
        for v in range(start - 800, start + 801, 100):
            y = ctr + (alt - v) * px_ft
            if y < y0 or y > y1:
                continue
            if v % 500 == 0:
                pygame.draw.line(surf, C.WHITE, (x + 12, y), (x + 40, y), 2)
                lbl = self.font["sm"].render(f"{int(v)}", True, C.WHITE)
                surf.blit(lbl, (x + 44, y - 8))
            elif v % 100 == 0:
                pygame.draw.line(surf, C.WHITE, (x + 12, y), (x + 34, y), 1)

        box = pygame.Rect(x, ctr - 16, w, 32)
        pygame.draw.rect(surf, C.BLACK, box)
        pygame.draw.rect(surf, C.WHITE, box, 2)
        txt = self.font["lg"].render(f"{int(alt)}", True, C.WHITE)
        surf.blit(txt, (x + 6 + (w - txt.get_width()) // 2, ctr - 17))
        baro = self.font["xs"].render("BARO 1013", True, C.GREEN)
        surf.blit(baro, (x + 18, y1 + 8))

    # ------------------------------------------------------------------
    # VERTICAL SPEED INDICATOR
    # ------------------------------------------------------------------
    def _vsi(self, surf, d):
        x, w = 830, 60
        y0, y1 = 150, 508
        ctr = (y0 + y1) // 2
        px = 0.09                       # px per fpm
        vsi = max(-2000, min(2000, d["vsi_fpm"]))

        for v in range(-2000, 2001, 500):
            if v == 0:
                continue
            y = ctr - v * px
            if y < y0 or y > y1:
                continue
            pygame.draw.line(surf, C.WHITE, (x + w - 22, y), (x + w - 8, y), 2 if v % 1000 == 0 else 1)

        y = ctr - vsi * px
        pygame.draw.line(surf, C.GREEN, (x + w - 34, y), (x + w, y), 3)
        pygame.draw.polygon(surf, C.GREEN, [(x + w, y), (x + w - 8, y - 5), (x + w - 8, y + 5)])
        if abs(vsi) > 150:
            lbl = self.font["md"].render(f"{int(vsi)}", True, C.GREEN)
            surf.blit(lbl, (x, ctr - 12))

    # ------------------------------------------------------------------
    # HEADING TAPE
    # ------------------------------------------------------------------
    def _heading_tape(self, surf, d):
        y = self.H - 62
        x0, x1 = 120, self.W - 120
        ctr = (x0 + x1) // 2
        px_deg = 2.2
        hdg = d["heading_deg"] % 360.0

        for deg in range(-40, 41, 5):
            h = (hdg + deg) % 360.0
            x = ctr + deg * px_deg
            if x < x0 or x > x1:
                continue
            if h % 30 == 0:
                pygame.draw.line(surf, C.WHITE, (x, y + 14), (x, y + 30), 2)
                name = {0: "N", 90: "E", 180: "S", 270: "W"}.get(int(h), str(int(h // 10) * 10))
                lbl = self.font["sm"].render(name, True, C.WHITE)
                surf.blit(lbl, (x - lbl.get_width() // 2, y + 34))
            elif h % 10 == 0:
                pygame.draw.line(surf, C.WHITE, (x, y + 14), (x, y + 26), 2)
            else:
                pygame.draw.line(surf, C.DIM, (x, y + 14), (x, y + 24), 1)

        # current heading box
        box = pygame.Rect(ctr - 42, y - 12, 84, 30)
        pygame.draw.rect(surf, C.BLACK, box)
        pygame.draw.rect(surf, C.WHITE, box, 2)
        txt = self.font["lg"].render(f"{int(hdg):03d}", True, C.WHITE)
        surf.blit(txt, (ctr - txt.get_width() // 2, y - 14))
        pygame.draw.polygon(surf, C.WHITE, [(ctr, y - 14), (ctr - 6, y - 2), (ctr + 6, y - 2)])

    # ------------------------------------------------------------------
    def _annunciators(self, surf, d):
        x, y = 30, 48
        boxes = []
        if d.get("ap", True):
            boxes.append(("AP", C.GREEN))
        if d.get("mode", "HDG") == "HDG":
            boxes.append(("HDG", C.CYAN))
        if d.get("alt_hold", False):
            boxes.append(("ALT", C.CYAN))
        for i, (name, col) in enumerate(boxes):
            bx = pygame.Rect(x + i * 92, y, 80, 26)
            pygame.draw.rect(surf, C.BLACK, bx)
            pygame.draw.rect(surf, col, bx, 2)
            lbl = self.font["sm"].render(name, True, col)
            surf.blit(lbl, (bx.x + 8, bx.y + 4))

        g = d.get("g", 1.0)
        gt = self.font["md"].render(f"G {g:.1f}", True, C.CYAN if g < 3 else C.AMBER)
        surf.blit(gt, (self.W - 110, 48))

        src = self.font["xs"].render("SRC: RAW" if d.get("raw", False) else "SRC: KALMAN-FILTERED",
                                     True, C.DIM if d.get("raw", False) else C.GREEN)
        surf.blit(src, (30, 12))

    def _warnings(self, surf, d):
        cx = self.cx
        stall = d.get("stall", False)
        if stall:
            blink = int(pygame.time.get_ticks() // 250) % 2 == 0
            if blink:
                st = self.font["xl"].render("STALL", True, C.RED)
                surf.blit(st, (cx - st.get_width() // 2, 96))
            pu = self.font["md"].render("PULL UP", True, C.AMBER)
            surf.blit(pu, (cx - pu.get_width() // 2, 150))
            ov = self.font["md"].render("MIN SPEED", True, C.AMBER)
            surf.blit(ov, (cx - ov.get_width() // 2, 176))
        elif d.get("raw", False) and d.get("alt_spike", False):
            st = self.font["lg"].render("SENSOR FAULT", True, C.AMBER)
            surf.blit(st, (cx - st.get_width() // 2, 100))