"""Exterior 3D view -- chase camera behind the aircraft.

A small software 3D renderer (no GPU deps): camera placed behind/above the jet,
perspective projection of a ground grid plus a stylised aircraft mesh, oriented
from the live heading / pitch / roll. Painted with the painter's algorithm.
"""

import math

import pygame

import config as C

NEAR = 1.0


def _clip_near(p1, p2):
    """Clip a camera-space segment to z > NEAR. Returns None if fully behind."""
    z1, z2 = p1[2], p2[2]
    if z1 < NEAR and z2 < NEAR:
        return None
    if z1 < NEAR:
        t = (NEAR - z1) / (z2 - z1)
        p1 = (p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1]), NEAR)
    elif z2 < NEAR:
        t = (NEAR - z2) / (z1 - z2)
        p2 = (p2[0] + t * (p1[0] - p2[0]), p2[1] + t * (p1[1] - p2[1]), NEAR)
    return p1, p2


class View3D:
    def __init__(self, width=C.VIEW3D_W, height=C.VIEW3D_H):
        self.W = width
        self.H = height
        self.font = {
            "xs": pygame.font.SysFont("consolas", 11),
            "sm": pygame.font.SysFont("consolas", 15),
            "md": pygame.font.SysFont("consolas", 20, bold=True),
        }
        self.f = (height / 2) / math.tan(math.radians(60) / 2)
        self.cam_back = 170.0
        self.cam_up = 95.0
        self._mesh = self._build_mesh()

    # ------------------------------------------------------------------
    def render(self, surf, ac):
        # camera basis
        hdr = math.radians(ac.heading)
        fwd = (math.sin(hdr), 0.0, -math.cos(hdr))
        right = (math.cos(hdr), 0.0, math.sin(hdr))
        up = (0.0, 1.0, 0.0)

        cam = (ac.x - fwd[0] * self.cam_back + up[0] * self.cam_up,
               ac.y - fwd[1] * self.cam_back + up[1] * self.cam_up,
               ac.z - fwd[2] * self.cam_back + up[2] * self.cam_up)
        look = (ac.x - cam[0], ac.y - cam[1], ac.z - cam[2])
        llen = math.sqrt(sum(c * c for c in look))
        cfwd = tuple(c / llen for c in look)
        # camera right = fwd x up(0,1,0)
        cr = (cfwd[2], 0.0, -cfwd[0])
        crl = math.sqrt(sum(c * c for c in cr))
        cr = tuple(c / crl for c in cr)
        cup = (cr[1] * cfwd[2] - cr[2] * cfwd[1],
               cr[2] * cfwd[0] - cr[0] * cfwd[2],
               cr[0] * cfwd[1] - cr[1] * cfwd[0])

        def cam_p(p):
            dx = p[0] - cam[0]; dy = p[1] - cam[1]; dz = p[2] - cam[2]
            return (dx * cr[0] + dy * cr[1] + dz * cr[2],
                    dx * cup[0] + dy * cup[1] + dz * cup[2],
                    dx * cfwd[0] + dy * cfwd[1] + dz * cfwd[2])

        def project(p):
            cp = cam_p(p)
            if cp[2] < NEAR:
                return None
            return (self.W / 2 + (cp[0] / cp[2]) * self.f,
                    self.H / 2 - (cp[1] / cp[2]) * self.f)

        # ---- sky / ground fill ----
        hz = cam_p((cam[0] + cfwd[0] * 20000, cam[1], cam[2] + cfwd[2] * 20000))
        hy = self.H / 2 - (hz[1] / hz[2]) * self.f if hz[2] > NEAR else self.H / 2
        hy = max(0, min(self.H, int(hy)))
        surf.fill(C.SKY, (0, 0, self.W, hy))
        surf.fill(C.GROUND, (0, hy, self.W, self.H - hy))
        pygame.draw.line(surf, C.HORIZON, (0, hy), (self.W, hy), 1)

        # ---- ground grid ----
        step, ext = 300.0, 3300.0
        for k in range(int(-ext), int(ext + step), int(step)):
            for a, b in [((k, 0, -ext), (k, 0, ext)),
                         ((-ext, 0, k), (ext, 0, k))]:
                seg = _clip_near(cam_p(a), cam_p(b))
                if not seg:
                    continue
                p1, p2 = seg
                s1 = (self.W / 2 + p1[0] / p1[2] * self.f, self.H / 2 - p1[1] / p1[2] * self.f)
                s2 = (self.W / 2 + p2[0] / p2[2] * self.f, self.H / 2 - p2[1] / p2[2] * self.f)
                pygame.draw.line(surf, C.DIM, s1, s2, 1)

        # ---- aircraft ----
        def body_to_world(bp):
            return (ac.x + fwd[0] * bp[0] + right[0] * bp[2],
                    ac.y + up[1] * bp[1],
                    ac.z + fwd[2] * bp[0] + right[2] * bp[2])

        # rotate body point by roll then pitch
        def body_roll(bp):
            r = math.radians(ac.roll)
            c, s = math.cos(r), math.sin(r)
            return (bp[0], bp[1] * c - bp[2] * s, bp[1] * s + bp[2] * c)

        def body_pitch(bp):
            r = math.radians(ac.pitch)
            c, s = math.cos(r), math.sin(r)
            return (bp[0] * c - bp[1] * s, bp[0] * s + bp[1] * c, bp[2])

        faces = []
        for vlist, col in self._mesh:
            pts = []
            for v in vlist:
                w = body_to_world(body_pitch(body_roll(v)))
                s = project(w)
                if s is None:
                    pts = None
                    break
                pts.append(s)
            if pts:
                cp = cam_p(body_to_world(body_pitch(body_roll(vlist[0]))))
                faces.append((cp[2], pts, col))
        faces.sort(key=lambda f: f[0], reverse=True)
        for _, pts, col in faces:
            if len(pts) == 2:
                pygame.draw.line(surf, col, pts[0], pts[1], 2)
            else:
                pygame.draw.polygon(surf, col, pts)

        self._overlay(surf, ac)

    # ------------------------------------------------------------------
    def _overlay(self, surf, ac):
        pygame.draw.rect(surf, (0, 0, 0), (0, 0, self.W, 26))
        t = self.font["xs"].render("EXT CAM · CHASE VIEW", True, C.GREEN)
        surf.blit(t, (8, 6))
        t = self.font["xs"].render(f"HDG {int(ac.heading % 360):03d}  PITCH {ac.pitch:+5.1f}  "
                                   f"ROLL {ac.roll:+5.1f}  ALT {int(ac.altitude)} FT", True, C.GREEN)
        surf.blit(t, (self.W - t.get_width() - 8, 6))

        # center crosshair
        pygame.draw.line(surf, C.WHITE, (self.W // 2 - 10, self.H // 2),
                         (self.W // 2 + 10, self.H // 2), 1)
        pygame.draw.line(surf, C.WHITE, (self.W // 2, self.H // 2 - 10),
                         (self.W // 2, self.H // 2 + 10), 1)

    # ------------------------------------------------------------------
    @staticmethod
    def _build_mesh():
        body = [
            (12, 1.3, 1.5), (12, 1.3, -1.5), (12, -1.3, 1.5), (12, -1.3, -1.5),
            (-16, 1.3, 1.5), (-16, 1.3, -1.5), (-16, -1.3, 1.5), (-16, -1.3, -1.5),
        ]
        nose = (20, 0, 0)
        wing_l = [(-1, 0.4, -17), (-1, 0.4, -2), (3, 0.4, -2), (3, 0.4, -17)]
        wing_r = [(-1, 0.4, 17), (-1, 0.4, 2), (3, 0.4, 2), (3, 0.4, 17)]
        tail_h = [(-14, 0.6, -5), (-14, 0.6, 5), (-9, 0.6, 5), (-9, 0.6, -5)]
        fin = [(-14, 0.5, 0), (-14, 4.6, 0), (-9, 4.6, 0), (-9, 0.5, 0)]

        faces = [
            ([nose, body[0], body[1]], C.CYAN),                 # nose tip (left side)
            ([nose, body[2], body[3]], C.CYAN),                 # nose tip (right side)
            ([nose, body[0], body[2]], C.CYAN),                 # nose top
            ([nose, body[1], body[3]], C.CYAN),                 # nose bottom
            ([body[0], body[1], body[5], body[4]], C.CYAN),     # fuselage left
            ([body[2], body[3], body[7], body[6]], C.CYAN),     # fuselage right
            ([body[0], body[2], body[6], body[4]], C.CYAN),     # fuselage top
            ([body[1], body[3], body[7], body[5]], C.CYAN),     # fuselage bottom
            ([body[4], body[5], body[7], body[6]], C.CYAN),     # tail
            (wing_l, C.WHITE),
            (wing_r, C.WHITE),
            (tail_h, C.WHITE),
            (fin, C.AMBER),
        ]
        return faces