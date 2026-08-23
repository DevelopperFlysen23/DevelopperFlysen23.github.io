"""HMI rendering: live ladder diagram + factory floor + tag table.

The ladder panel draws every rung with real contact/coil symbols whose color
tracks the scan result (energized green). The factory panel animates the
conveyor, boxes, sensors, vision gate, pneumatic pushers and chutes. The tag
table shows the full I/O map (forced tags highlighted amber).
"""

import pygame

import config as C


def _f(size):
    return pygame.font.SysFont("consolas", size, bold=True)


class Button:
    def __init__(self, rect, text, color=C.CYAN, key=None):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.color = color
        self.key = key


class HMI:
    def __init__(self, plc, process, gw):
        pygame.font.init()
        self.plc = plc
        self.process = process
        self.gw = gw
        self.font = _f(13)
        self.fm = _f(12)
        self.sm = _f(11)
        self.xs = _f(10)
        ox, oy = C.LADDER_W, C.HDR_H
        self.buttons = [
            Button((ox + 20, oy + 636, 96, 38), "START", C.OK, key=pygame.K_1),
            Button((ox + 128, oy + 636, 96, 38), "STOP", C.WARN, key=pygame.K_2),
            Button((ox + 236, oy + 636, 96, 38), "RESET", C.CYAN, key=pygame.K_3),
            Button((ox + 344, oy + 636, 96, 38), "E-STOP", C.RED, key=pygame.K_4),
        ]
        self._stuck_button = Button((ox + 640, oy + 636, 220, 38), "JAM SIM",
                                    C.AMBER, key=pygame.K_5)

    # ------------------------------------------------------------------
    def render(self, surf):
        self._header(surf)
        self._ladder(surf)
        self._factory(surf)
        self._tags(surf)

    # ---------------- header ----------------
    def _header(self, surf):
        surf.fill(C.PANEL, (0, 0, C.WIN_W, C.HDR_H))
        surf.blit(self.fm.render("VIRTUAL_PLC :: FACTORY-01", True, C.CYAN), (14, 12))
        st = "RUN" if self.plc.running else "STOP"
        col = C.GREEN if self.plc.running else C.RED
        surf.blit(self.fm.render("PLC: " + st, True, col), (260, 12))
        surf.blit(self.fm.render(f"SCAN: {self.plc.scan_us}us", True, C.WHITE), (360, 12))
        surf.blit(self.fm.render(f"CYCLE: {self.plc.cycle}", True, C.WHITE), (480, 12))
        mq = "ON" if self.gw.connected else "OFF"
        mcol = C.GREEN if self.gw.connected else C.RED
        surf.blit(self.fm.render("MQTT: " + mq, True, mcol), (630, 12))
        surf.blit(self.fm.render("HMI :: ladder editor + factory + tag table",
                                 True, C.DIM), (1000, 12))

    # ---------------- ladder panel ----------------
    def _ladder(self, surf):
        x0, y0 = 0, C.HDR_H
        surf.fill(C.BG, (x0, y0, C.LADDER_W, C.BODY_H))
        surf.blit(self.fm.render("LADDER LOGIC // bottling-line program (scan cycle)",
                                 True, C.AMBER), (14, y0 + 6))
        rh = 42
        y = y0 + 28
        for rung in self.plc.rungs:
            col = C.GREEN if rung.energized else C.DIM
            # power rail
            pygame.draw.line(surf, C.WHITE, (34, y + 2), (34, y + 20), 2)
            pygame.draw.line(surf, C.WHITE, (30, y + 2), (30, y + 20), 2)
            pygame.draw.line(surf, C.WHITE, (30, y + 20), (34, y + 20), 2)
            x = 44
            for el in rung.series:
                x += self._series_element(surf, el, x, y + 11, col) + 10
            x += 8
            self._output(surf, rung.output, x, y + 11, rung.energized)
            # rung number + comment
            surf.blit(self.xs.render(f"r{self.plc.rungs.index(rung)}",
                                     True, C.DIM), (4, y + 4))
            surf.blit(self.xs.render(rung.comment, True, C.DIM), (6, y + 24))
            y += rh

    def _series_element(self, surf, el, x, y, col):
        if isinstance(el, (str,)) or not hasattr(el, "eval"):
            return 20
        cls = el.__class__.__name__
        if cls == "XIC" or cls == "XIO":
            e = el.eval(self.plc.tags)
            c = C.GREEN if e else C.DIM
            pygame.draw.line(surf, c, (x, y), (x + 9, y), 2)
            pygame.draw.line(surf, c, (x + 10, y - 12), (x + 10, y + 12), 2)
            if cls == "XIO":
                pygame.draw.line(surf, c, (x + 5, y + 12), (x + 15, y - 12), 2)
            pygame.draw.line(surf, c, (x + 18, y - 12), (x + 18, y + 12), 2)
            pygame.draw.line(surf, c, (x + 19, y), (x + 27, y), 2)
            lbl = self.xs.render(el.label(), True, c)
            surf.blit(lbl, (x + 2, y + 15))
            return 27
        if cls == "Branch":
            c = C.GREEN if el.eval(self.plc.tags) else C.DIM
            pygame.draw.line(surf, c, (x, y - 12), (x, y + 12), 2)
            pygame.draw.line(surf, c, (x, y - 10), (x + 14, y - 10), 2)
            pygame.draw.line(surf, c, (x, y + 10), (x + 14, y + 10), 2)
            pygame.draw.line(surf, c, (x + 14, y - 10), (x + 14, y + 10), 2)
            surf.blit(self.xs.render("OR", True, c), (x + 17, y - 5))
            return 30
        return 20

    def _output(self, surf, out, x, y, energized):
        c = C.GREEN if energized else C.DIM
        tag = out.label()
        import ladder as L
        if isinstance(out, L.OTE):
            pygame.draw.circle(surf, c, (x + 9, y), 9, 0 if energized else 1)
            surf.blit(self.xs.render("()", True, c), (x + 3, y - 6))
            surf.blit(self.xs.render(tag, True, c), (x, y + 15))
        elif isinstance(out, (L.OTL, L.OTU)):
            pygame.draw.circle(surf, c, (x + 9, y), 9, 0 if energized else 1)
            surf.blit(self.xs.render(("L" if isinstance(out, L.OTL) else "U"),
                                     True, c), (x + 6, y - 6))
            surf.blit(self.xs.render(tag, True, c), (x, y + 15))
        elif isinstance(out, (L.Ton, L.Ctu, L.CtuReset)):
            t = self.plc.tags
            if isinstance(out, L.Ton):
                txt = f"TON {t[out.tag].value:.1f}/{out.preset}"
            elif isinstance(out, L.CtuReset):
                txt = f"CTU_RST {out.tag}"
            else:
                txt = f"CTU {t[out.tag].value}/{out.preset}"
            box = pygame.Rect(x, y - 16, 104, 32)
            pygame.draw.rect(surf, c, box, 0 if energized else 1)
            surf.blit(self.xs.render(txt, True, c), (x + 4, y - 10))
            surf.blit(self.xs.render(tag, True, c), (x + 2, y + 16))
        elif isinstance(out, L.Outputs):
            xx = x
            for o in out.outputs:
                self._output(surf, o, xx, y, energized)
                xx += 88

    # ---------------- factory panel ----------------
    def _factory(self, surf):
        ox, oy = C.LADDER_W, C.HDR_H
        surf.fill(C.BG, (ox, oy, C.FACTORY_W, C.BODY_H))
        surf.blit(self.fm.render("FACTORY FLOOR :: bottling & sorting line",
                                 True, C.AMBER), (ox + 14, oy + 6))
        F = C.FAC
        bx, by, bw, bh = F["belt"]
        # conveyor bed
        pygame.draw.rect(surf, (18, 28, 36), (bx - 14, by - 16, bw + 28, bh + 30))
        pygame.draw.rect(surf, (30, 42, 52), (bx, by, bw, bh))
        # moving stripes
        off = self.process.belt
        for k in range(int(-off), bw, 40):
            pygame.draw.line(surf, (52, 66, 76), (bx + k, by + 4), (bx + k, by + bh - 4), 2)
        # rollers
        for rx in (bx, bx + bw):
            pygame.draw.circle(surf, C.DIM, (rx, by + bh // 2), 12)
            pygame.draw.circle(surf, (52, 66, 76), (rx, by + bh // 2), 12, 2)

        # chutes A (top) and B (bottom) with bins
        self._chute(surf, "A", (500, 168), (490, by), (550, by), oy)
        self._chute(surf, "B", (710, 496), (690, by + bh), (750, by + bh), oy)

        # vision gate
        vx, vy, vw, vh = F["vision"]
        vcol = C.GREEN if self.plc.tags["V1_PRESENT"].value else C.DIM
        pygame.draw.line(surf, vcol, (vx + vw // 2, by - 40), (vx + vw // 2, by - 6), 2)
        pygame.draw.polygon(surf, vcol, [(vx + vw // 2, vy - 30),
                                         (vx + vw // 2 - 12, vy + 4),
                                         (vx + vw // 2 + 12, vy + 4)])
        surf.blit(self.sm.render("VISION", True, vcol), (vx + 4, vy + 12))

        # sensors
        self._sensor(surf, "S1", F["entry"], oy)
        self._sensor(surf, "S2", F["s2"], oy)
        self._sensor(surf, "S3", F["s3"], oy)

        # pushers
        self._pusher(surf, "A", 495, by, 90, 1.0 - self.process.pusher["A"], oy)
        self._pusher(surf, "B", 690, by + bh, 90, self.process.pusher["B"], oy)

        # boxes
        for b in self.process.boxes:
            col = C.AMBER if b["type"] == "A" else (C.CYAN if b["type"] == "B" else (120, 120, 120))
            if b.get("stuck"):
                col = C.RED
            r = pygame.Rect(b["x"] + ox, b["y"] + oy, b["w"], b["h"])
            pygame.draw.rect(surf, col, r, 0)
            pygame.draw.rect(surf, C.BG, r, 1)

        # buttons
        for b in self.buttons:
            pygame.draw.rect(surf, (10, 20, 28), b.rect)
            pygame.draw.rect(surf, b.color, b.rect, 1)
            surf.blit(self.fm.render(b.text, True, b.color), (b.rect.x + 10, b.rect.y + 10))
        pygame.draw.rect(surf, (10, 20, 28), self._stuck_button.rect)
        pygame.draw.rect(surf, C.AMBER, self._stuck_button.rect, 1)
        surf.blit(self.fm.render("JAM SIM", True, C.AMBER),
                  (self._stuck_button.rect.x + 10, self._stuck_button.rect.y + 10))

    def _chute(self, surf, name, bin_pos, p1, p2, oy):
        c = C.GREEN if self.plc.tags[f"CTU_{name}"].value > 0 else C.DIM
        bx, by = bin_pos
        pygame.draw.polygon(surf, (26, 36, 46), [p1, (p1[0] + 10, p1[1]), (p2[0] - 10, p2[1]), p2])
        pygame.draw.polygon(surf, C.DIM, [(bx - 45, by + 18), (bx - 45, by + 46),
                                          (p1[0] - 6, p1[1]), (p1[0] + 6, p1[1])], 2)
        pygame.draw.polygon(surf, C.DIM, [(bx + 45, by + 18), (bx + 45, by + 46),
                                          (p2[0] - 6, p2[1]), (p2[0] + 6, p2[1])], 2)
        pygame.draw.rect(surf, (26, 36, 46), (bx - 45, by + 28, 90, 18))
        surf.blit(self.fm.render(f"CHUTE_{name}", True, c), (bx - 42, by - 16))
        surf.blit(self.fm.render(f"CTU_{name}: {self.plc.tags[f'CTU_{name}'].value}",
                                 True, c), (bx - 30, by + 32))

    def _sensor(self, surf, name, z, oy):
        x, y, w, h = z
        on = self.plc.tags[name].value
        c = C.GREEN if on else C.DIM
        cx = x + w // 2 + C.LADDER_W
        cy = y + h // 2 + oy
        pygame.draw.polygon(surf, c, [(cx, cy - 10), (cx + 10, cy), (cx, cy + 10), (cx - 10, cy)],
                            0 if on else 1)
        surf.blit(self.sm.render(name, True, c), (cx - 8, cy + 12))

    def _pusher(self, surf, name, x, by, height, prog, oy):
        ox = C.LADDER_W
        col = C.GREEN if self.plc.tags[f"PUSHER_{name}"].value else C.DIM
        if name == "A":       # below belt, extends UP
            top = int(by - 10 - (height - 20) * prog)
            pygame.draw.rect(surf, (26, 36, 46), (x + ox, top, 60, by - 10 - top))
            pygame.draw.rect(surf, col, (x + ox + 10, top, 40, by - 10 - top), 2)
            pygame.draw.line(surf, col, (x + ox + 30, top), (x + ox + 30, top + 12), 4)
        else:                 # above belt, extends DOWN
            bot = int(by + 10 + (height - 20) * prog)
            pygame.draw.rect(surf, (26, 36, 46), (x + ox, by + 10, 60, bot - by - 10))
            pygame.draw.rect(surf, col, (x + ox + 10, by + 10, 40, bot - by - 10), 2)
            pygame.draw.line(surf, col, (x + ox + 30, bot), (x + ox + 30, bot - 12), 4)
        surf.blit(self.sm.render("PUSHER_" + name, True, col),
                  (x + ox - 6, by + 14 + (30 if name == "B" else -40)))

    # ---------------- tag table ----------------
    def _tags(self, surf):
        y0 = C.HDR_H + C.BODY_H
        surf.fill(C.PANEL, (0, y0, C.WIN_W, C.TAG_H))
        surf.blit(self.fm.render("TAG TABLE // I/O MAP", True, C.AMBER), (14, y0 + 4))
        cols = 5
        cw = C.WIN_W // cols
        order = [k for k, t in self.plc.tags.items() if t.kind == "I"]
        order += [k for k, t in self.plc.tags.items() if t.kind == "O"]
        order += [k for k, t in self.plc.tags.items() if t.kind == "M"]
        for i, name in enumerate(order):
            t = self.plc.tags[name]
            col = C.AMBER if t.forced else (C.WHITE if t.kind == "M" else
                                            (C.GREEN if t.value else C.DIM))
            col = C.GREEN if (t.value and not t.forced) else col
            x = (i % cols) * cw + 14
            y = y0 + 24 + (i // cols) * 22
            txt = f"{name}={t.value}"
            surf.blit(self.sm.render(txt, True, col), (x, y))
            if t.forced:
                surf.blit(self.xs.render("[F]", True, C.AMBER), (x + cw - 30, y))

    # ---------------- interaction ----------------
    def handle_click(self, pos):
        for b in self.buttons:
            if b.rect.collidepoint(pos):
                return b.text
        if self._stuck_button.rect.collidepoint(pos):
            return "JAM SIM"
        return None