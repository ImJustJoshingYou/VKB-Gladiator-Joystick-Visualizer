#!/usr/bin/env python3
"""VKB Joystick Overlay - always-on-top, click-through overlay showing your
Gladiator EVO OT L and Gladiator EVO R. Configure everything from the Setup
window (tray icon -> Setup). Windows 10/11. Games must run in borderless/windowed mode."""
import os, sys, json, copy, math
from pathlib import Path
os.environ.setdefault("SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS", "1")  # read sticks while game has focus
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame
from PySide6.QtCore import Qt, QTimer, QRectF, QPointF
from PySide6.QtGui import QPainter, QColor, QPen, QPolygonF, QIcon, QPixmap, QFont, QBrush
import numpy as np
from PySide6 import QtWidgets as W

CFG_PATH = Path.home() / ".vkb_overlay.json"
SLOTS = [("L", "Gladiator EVO OT L (left)"), ("R", "Gladiator EVO R (right)")]
DEFAULT = {"corner": "bottom-right", "monitor": 0, "margin": 24, "scale": 1.0, "opacity": 0.9,
           "grid": False, "backing": False, "view": "3d", "yaw": 14, "elev": 18, "startup_dialog": True,
           "L": {"name": "", "axes": [0, 1, 5], "inv": [False, False, False]},
           "R": {"name": "", "axes": [0, 1, 5], "inv": [False, False, False]}}
BW, BH, GAP, PAD = 220, 250, 10, 6
BODY, GRIP, EDGE = QColor("#1d1f23"), QColor("#15171a"), QColor("#3d4047")
GRY, LGRY, RED, LIT, PADC = QColor("#4a4d54"), QColor("#8a8f98"), QColor("#d7261e"), QColor("#ff9f1a"), QColor("#2a2c31")


def load_cfg():
    cfg = copy.deepcopy(DEFAULT)
    try:
        user = json.loads(CFG_PATH.read_text())
        for k, v in user.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                cfg[k].update(v)
            else:
                cfg[k] = v
    except Exception:
        pass
    return cfg


class Input:
    def __init__(self):
        pygame.init(); pygame.joystick.init(); self.joys = []; self.rescan()

    def rescan(self):
        self.joys = [pygame.joystick.Joystick(i) for i in range(pygame.joystick.get_count())]

    def pump(self):
        changed = False
        for e in pygame.event.get():
            if e.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                changed = True
        if changed or len(self.joys) != pygame.joystick.get_count():
            self.rescan()

    def find(self, name):
        for j in self.joys:
            if name and j.get_name() == name:
                return j
        return None


# ---------- drawing ----------
def rr(p, x, y, w, h, r, fill, edge=EDGE):
    p.setPen(QPen(edge, 1.2)); p.setBrush(fill); p.drawRoundedRect(QRectF(x, y, w, h), r, r)

def circ(p, cx, cy, r, fill, edge=EDGE):
    p.setPen(QPen(edge, 1.2)); p.setBrush(fill); p.drawEllipse(QPointF(cx, cy), r, r)

def draw_base(p):
    p.setPen(QPen(EDGE, 1.5)); p.setBrush(BODY)
    p.drawPolygon(QPolygonF([QPointF(14, 246), QPointF(206, 246), QPointF(192, 194), QPointF(28, 194)]))
    for x in (78, 110, 142): rr(p, x - 9, 206, 18, 8, 3, GRY)
    for x in (50, 170): rr(p, x - 10, 220, 20, 22, 6, GRY)
    rr(p, 94, 220, 32, 22, 5, LGRY)

def draw_grip(p, tw, trig, mirror, length):
    p.save()
    if mirror: p.scale(-1, 1)
    rr(p, -26, -length, 52, length, 14, GRIP)
    p.setBrush(GRIP); p.drawEllipse(QRectF(-40, -length * .6, 32, length * .5))
    p.setPen(QPen(GRY, 1))
    for y in range(-40, -10, 5): p.drawLine(-17, y, 17, y)
    rr(p, 20, -34, 28, 10, 5, PADC)
    rr(p, -42, -length * .72, 16, 9, 3, LGRY)
    p.translate(0, -(length + 29)); p.rotate(tw * 9)
    rr(p, -50, -41, 100, 82, 18, GRIP)
    rr(p, -37, -37, 22, 22, 4, BODY); rr(p, -32, -32, 12, 12, 2, GRY)
    rr(p, 13, -39, 24, 26, 6, BODY); rr(p, 18, -35, 14, 18, 3, LGRY)
    p.setPen(QPen(BODY, 1))
    for y in (-30, -26, -22): p.drawLine(18, y, 32, y)
    circ(p, 0, 7, 17, BODY); circ(p, 0, 7, 12, GRY)
    p.setBrush(Qt.BrushStyle.NoBrush); p.setPen(QPen(LGRY, 1))
    for r in (4, 7, 10): p.drawEllipse(QPointF(0, 7), r, r)
    circ(p, -30, 15, 9, RED); circ(p, 4, 31, 5, GRY)
    rr(p, -8, -39, 16, 3, 1.5, QColor("#8fb2d6"))
    circ(p, 41, -30, 4, LIT if trig else BODY)
    p.restore()

def draw_device(p, kind, st):
    draw_base(p)
    p.save(); p.translate(110, 204)
    p.rotate(st["x"] * 12); s = 1 + 0.07 * st["y"]; p.scale(s, s)
    if kind == "R":
        rr(p, -9, -16, 18, 16, 3, BODY)
        draw_grip(p, st["t"], st["trig"], False, 118)
    else:
        rr(p, -9, -56, 18, 56, 4, BODY); rr(p, -64, -64, 76, 20, 8, BODY)
        p.save(); p.translate(-56, -52); p.rotate(46)
        draw_grip(p, st["t"], st["trig"], True, 84); p.restore()
    p.restore()


def top_panel(p, trig, mirror):
    p.save()
    if mirror: p.scale(-1, 1)
    rr(p, -24, -10, 48, 40, 14, BODY)
    rr(p, -19, -4, 14, 14, 3, GRY); rr(p, 6, -5, 14, 16, 4, LGRY)
    circ(p, 0, 17, 9, GRY); circ(p, 0, 17, 5, BODY); circ(p, -17, 18, 5, RED)
    p.restore()

def draw_top(p, kind, st):
    p.setPen(QPen(EDGE, 1.5)); p.setBrush(BODY); p.drawRoundedRect(QRectF(12, 14, 196, 200), 16, 16)
    rr(p, 24, 150, 172, 56, 10, GRIP)
    for x in (78, 110, 142): rr(p, x - 9, 157, 18, 9, 3, GRY)
    for x in (50, 170): rr(p, x - 10, 172, 20, 26, 6, GRY)
    rr(p, 94, 172, 32, 26, 5, LGRY)
    for mx, my in ((24, 26), (196, 26), (24, 138), (196, 138)): circ(p, mx, my, 3, GRIP)
    f = QFont(); f.setPixelSize(9); p.setFont(f); p.setPen(QPen(GRY)); p.drawText(QRectF(12, 16, 196, 12), Qt.AlignmentFlag.AlignCenter, "FRONT")
    cx, cy = (124 if kind == "L" else 110), 84
    amp = 36 if kind == "L" else 42
    p.setBrush(Qt.BrushStyle.NoBrush); p.setPen(QPen(GRY, 1, Qt.PenStyle.DashLine))
    p.drawEllipse(QPointF(cx, cy), 56, 56); p.drawEllipse(QPointF(cx, cy), 28, 28)
    p.drawLine(cx - 56, cy, cx + 56, cy); p.drawLine(cx, cy - 56, cx, cy + 56)
    ox, oy = cx + st["x"] * amp, cy + st["y"] * amp
    p.setPen(QPen(LGRY, 5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)); p.drawLine(QPointF(cx, cy), QPointF(ox, oy))
    circ(p, cx, cy, 7, BODY)
    p.save(); p.translate(ox, oy)
    if kind == "R":
        p.rotate(st["t"] * 35)
        rr(p, -27, -36, 54, 72, 24, GRIP); top_panel(p, st["trig"], False)
        rr(p, -8, -31, 16, 12, 4, LIT if st["trig"] else LGRY)
    else:
        rr(p, -64, -10, 76, 20, 8, BODY)
        rr(p, -84, -21, 108, 42, 20, GRIP)
        p.save(); p.translate(22, 0); p.rotate(st["t"] * 30)
        rr(p, -26, -30, 52, 60, 18, GRIP); top_panel(p, st["trig"], True)
        circ(p, -30, -24, 4, LIT if st["trig"] else BODY)
        p.restore()
    p.restore()


# ---------- 3D engine (software, painter's algorithm) ----------
def Tm(x, y, z):
    m = np.eye(4); m[:3, 3] = (x, y, z); return m
def Rxm(a):
    c, s_ = math.cos(a), math.sin(a); return np.array([[1, 0, 0, 0], [0, c, -s_, 0], [0, s_, c, 0], [0, 0, 0, 1.]])
def Rym(a):
    c, s_ = math.cos(a), math.sin(a); return np.array([[c, 0, s_, 0], [0, 1, 0, 0], [-s_, 0, c, 0], [0, 0, 0, 1.]])
def Rzm(a):
    c, s_ = math.cos(a), math.sin(a); return np.array([[c, -s_, 0, 0], [s_, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])
def Mx(pos=(0, 0, 0), rot=(0, 0, 0), scl=(1, 1, 1)):
    return Tm(*pos) @ Rxm(rot[0]) @ Rym(rot[1]) @ Rzm(rot[2]) @ np.diag([scl[0], scl[1], scl[2], 1.])

def box(w, h, d):
    x, y, z = w / 2, h / 2, d / 2
    v = [[-x, -y, -z], [x, -y, -z], [x, y, -z], [-x, y, -z], [-x, -y, z], [x, -y, z], [x, y, z], [-x, y, z]]
    f = []
    for a, b, c, d_ in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 3, 7, 4)):
        f += [(a, b, c), (a, c, d_)]
    return np.array(v, float), f

def cyl(rt, rb, h, seg=12):
    v, f = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg; v.append((rt * math.cos(a), h / 2, rt * math.sin(a)))
    for i in range(seg):
        a = 2 * math.pi * i / seg; v.append((rb * math.cos(a), -h / 2, rb * math.sin(a)))
    v += [(0, h / 2, 0), (0, -h / 2, 0)]
    for i in range(seg):
        j = (i + 1) % seg
        f += [(i, j, seg + j), (i, seg + j, seg + i), (2 * seg, j, i), (2 * seg + 1, seg + i, seg + j)]
    return np.array(v, float), f

def sphere(r=1.0, ws=10, hs=7):
    v, f = [], []
    for a in range(hs + 1):
        ph = math.pi * a / hs
        for b in range(ws):
            th = 2 * math.pi * b / ws
            v.append((r * math.sin(ph) * math.cos(th), r * math.cos(ph), r * math.sin(ph) * math.sin(th)))
    for a in range(hs):
        for b in range(ws):
            c = (b + 1) % ws; i0, i1 = a * ws + b, a * ws + c; j0, j1 = (a + 1) * ws + b, (a + 1) * ws + c
            f += [(i0, i1, j1), (i0, j1, j0)]
    return np.array(v, float), f

def prism(profile, width):
    n = len(profile); v = []
    for z, y in profile: v.append((-width / 2, y, z))
    for z, y in profile: v.append((width / 2, y, z))
    f = []
    for i in range(n):
        j = (i + 1) % n; f += [(i, j, n + j), (i, n + j, n + i)]
    for i in range(1, n - 1): f += [(0, i, i + 1), (n, n + i, n + i + 1)]
    return np.array(v, float), f

def rot_about(V, P, a, ang):
    k = np.asarray(a, float); k = k / np.linalg.norm(k); v = V - P; c, s_ = math.cos(ang), math.sin(ang)
    return v * c + np.cross(k, v) * s_ + np.outer(v @ k, k) * (1 - c) + P

class Builder:
    def __init__(self): self.V, self.F, self.C, self.N, self.n = [], [], [], [], 0
    def add(self, prim, M, color, node=0):
        v, f = prim; w = (np.c_[v, np.ones(len(v))] @ M.T)[:, :3]; f = np.array(f)
        c = w.mean(0); a, b, d = w[f[:, 0]], w[f[:, 1]], w[f[:, 2]]
        nrm = np.cross(b - a, d - a); cen = (a + b + d) / 3
        flip = np.einsum('ij,ij->i', nrm, cen - c) < 0
        f[flip] = f[flip][:, [0, 2, 1]]
        self.V.append(w); self.F.append(f + self.n); self.C += [color] * len(f); self.N += [node] * len(v); self.n += len(v)
    def done(self, **kw):
        return Model(np.vstack(self.V), np.vstack(self.F), np.array(self.C, float), np.array(self.N), **kw)

class Model:
    def __init__(self, V, F, C, node, gp, wp, wa, tp, ta, tang, tilt, look, rad):
        self.V, self.F, self.C, self.node = V, F, C, node
        self.gp, self.wp, self.wa, self.tp, self.ta, self.tang, self.tilt = gp, wp, wa, tp, ta, tang, tilt
        self.look, self.rad, self.cache = np.array(look, float), rad, {}

    def pose(self, st):
        V = self.V.copy(); nd = self.node
        if st["trig"]:
            m = nd == 3; V[m] = rot_about(V[m], self.tp, self.ta, self.tang)
        m = (nd == 2) | (nd == 3); V[m] = rot_about(V[m], self.wp, self.wa, st["t"] * .6)
        m = nd >= 1; R = Rxm(st["y"] * self.tilt)[:3, :3] @ Rzm(-st["x"] * self.tilt)[:3, :3]
        V[m] = (V[m] - self.gp) @ R.T + self.gp
        return V

    def draw(self, p, st, yaw, elev):
        V = self.pose(st); ph = math.pi / 2 - elev
        cam = self.look + self.rad * np.array([math.sin(ph) * math.sin(yaw), math.cos(ph), math.sin(ph) * math.cos(yaw)])
        fwd = self.look - cam; fwd /= np.linalg.norm(fwd)
        right = np.cross(fwd, [0, 1, 0]); right /= np.linalg.norm(right); up = np.cross(right, fwd)
        rel = V - cam; Z = np.maximum(rel @ fwd, .3)
        sx = 110 + 343.0 * (rel @ right) / Z; sy = 128 - 343.0 * (rel @ up) / Z
        tri = V[self.F]; n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; cen = tri.mean(1)
        vis = np.einsum('ij,ij->i', n, cam - cen) > 0
        L = -.45 * right + .6 * up - .66 * fwd; L /= np.linalg.norm(L)
        shade = .42 + .75 * np.clip(n @ L, 0, 1); zc = Z[self.F].mean(1)
        idx = np.nonzero(vis)[0]; idx = idx[np.argsort(-zc[idx])]
        col = (np.clip(self.C * shade[:, None], 0, 255) // 8 * 8).astype(int).tolist()
        S = np.stack([sx, sy], 1).tolist(); Fl = self.F.tolist()
        for i in idx.tolist():
            a, b, c = Fl[i]; k = tuple(col[i]); br = self.cache.get(k)
            if br is None:
                qc = QColor(*k); br = self.cache[k] = (QPen(qc, 1), QBrush(qc))
            p.setPen(br[0]); p.setBrush(br[1])
            p.drawPolygon(QPolygonF([QPointF(*S[a]), QPointF(*S[b]), QPointF(*S[c])]))

BODYC, DK2C, GRYC, LGRYC, REDC, LEDC = (60, 63, 71), (38, 41, 47), (98, 102, 110), (152, 157, 167), (215, 38, 30), (106, 167, 216)
PI2 = math.pi / 2

def base3d(b, rails):
    b.add(box(5.8, .14, 5.0), Mx((0, .07, .1)), DK2C)
    b.add(prism([(2.4, .14), (2.4, .6), (1.0, 1.45), (-2.0, 1.55), (-2.2, .14)], 4.4), Mx(), BODYC)
    if rails:
        for x in (-2.3, 2.3): b.add(box(.3, 1.25, 3.8), Mx((x, .75, -.3)), BODYC)
    b.add(cyl(1.1, 1.3, .3, 16), Mx((0, 1.6, .1)), BODYC)
    FM = Tm(0, 1.03, 1.7) @ Rxm(-1.025)
    for x in (-1.3, 0, 1.3): b.add(cyl(.24, .24, .12, 8), FM @ Mx((x, .55, .05), (PI2, 0, 0)), GRYC)
    for x in (-.65, .65): b.add(box(.1, .05, .1), FM @ Mx((x, .55, .07)), LEDC)
    for x in (-1.35, 1.35): b.add(cyl(.45, .45, .3, 10), FM @ Mx((x, -.2, .12), (0, 0, PI2)), GRYC)
    b.add(box(.55, .95, .2), FM @ Mx((0, -.1, .1)), GRYC)
    b.add(cyl(.3, .3, .45, 10), FM @ Mx((0, -.3, .2), (0, 0, PI2)), LGRYC)

def build_R():
    b = Builder(); base3d(b, True)
    b.add(box(1.5, .05, .9), Mx((0, 1.76, .1)), DK2C)
    G = Tm(0, 1.75, .1); W = G @ Tm(0, .9, 0)
    b.add(cyl(.3, .3, 1.1, 10), G @ Mx((0, .5, 0)), DK2C, 1)
    t = lambda prim, M, c, nd=2: b.add(prim, W @ M, c, nd)
    t(cyl(.62, .7, .5, 12), Mx((0, .15, 0)), BODYC)
    t(cyl(.62, .85, 4.0, 16), Mx((0, 2.0, 0), scl=(1, 1, 1.25)), DK2C)
    for i in range(6): t(box(1.1, .05, .1), Mx((0, .4 + i * .15, .98)), BODYC)
    t(sphere(.7), Mx((-.45, 1.4, -.1), scl=(1, 1.3, 1.1)), DK2C)
    t(box(.9, .2, 1.2), Mx((.95, .9, .3), (0, 0, -.1)), (52, 55, 60))
    t(box(2.5, 2.3, .9), Mx((0, 5.2, .05)), BODYC)
    t(sphere(1, 12, 8), Mx((0, 5.2, .05), scl=(1.28, 1.18, .5)), BODYC)
    fz = .5
    t(box(.85, .85, .1), Mx((-.63, 5.58, fz)), DK2C); t(box(.5, .5, .22), Mx((-.63, 5.58, fz + .1)), GRYC)
    t(box(.7, .7, .1), Mx((.52, 5.53, fz)), DK2C); t(cyl(.3, .3, .55, 10), Mx((.52, 5.53, fz + .22), (0, 0, PI2)), LGRYC)
    t(cyl(.5, .5, .14, 14), Mx((-.05, 4.77, fz + .05), (PI2, 0, 0)), DK2C); t(cyl(.38, .4, .3, 14), Mx((-.05, 4.77, fz + .22), (PI2, 0, 0)), GRYC)
    t(cyl(.3, .3, .3, 12), Mx((-.78, 4.64, fz + .12), (PI2, 0, 0)), REDC); t(cyl(.16, .16, .1, 10), Mx((.07, 4.25, fz + .03), (PI2, 0, 0)), GRYC)
    t(box(.5, .07, .05), Mx((0, 6.07, fz + .02)), LEDC)
    t(box(.38, .3, .5), Mx((-1.08, 3.4, .1), (0, 0, .4)), LGRYC)
    t(box(.38, 1.1, .3), Mx((0, 2.95, -1.0)), GRYC, 3)
    P = lambda M, v: (M @ np.array(v, float))[:3]
    return b.done(gp=P(G, [0, 0, 0, 1]), wp=P(W, [0, 0, 0, 1]), wa=P(W, [0, 1, 0, 0]), tp=P(W, [0, 3.5, -.95, 1]),
                  ta=np.array([1., 0, 0]), tang=-.5, tilt=.3, look=(0, 4.3, .3), rad=15.5)

def build_OT():
    b = Builder(); base3d(b, False)
    G = Tm(0, 1.75, .1); W = G @ Tm(-2.2, 1.55, 0) @ Rzm(-.96)
    b.add(cyl(.34, .34, 1.5, 12), G @ Mx((0, .75, 0)), DK2C, 1)
    b.add(cyl(.5, .5, .5, 14), G @ Mx((0, 1.55, 0)), BODYC, 1)
    b.add(box(2.4, .46, .62), G @ Mx((-1.0, 1.55, 0)), BODYC, 1)
    t = lambda prim, M, c, nd=2: b.add(prim, W @ M, c, nd)
    t(cyl(.78, .86, .7, 14), Mx((0, .1, 0)), BODYC)
    t(cyl(.62, .8, 2.8, 16), Mx((0, 2.0, 0), scl=(1, 1, 1.15)), DK2C)
    t(sphere(.78), Mx((0, 1.3, -.1), scl=(1.05, 1.4, 1.1)), DK2C)
    t(box(1.55, 1.7, .8), Mx((0, 3.65, .05)), BODYC)
    t(sphere(.9, 12, 8), Mx((0, 3.65, .05), scl=(.95, 1, .5)), BODYC)
    fz = .5
    t(cyl(.11, .11, .25, 10), Mx((-.38, 4.1, fz + .05), (PI2, 0, 0)), LGRYC); t(sphere(.22, 8, 6), Mx((-.38, 4.1, fz + .2), scl=(1, 1, .6)), GRYC)
    t(cyl(.34, .34, .14, 12), Mx((-.38, 3.4, fz + .02), (PI2, 0, 0)), GRYC)
    t(box(.6, .6, .16), Mx((.4, 3.7, fz + .02)), GRYC)
    t(cyl(.22, .22, .16, 12), Mx((.38, 3.0, fz + .03), (PI2, 0, 0)), REDC)
    t(box(.3, .95, .4), Mx((-.9, 1.62, 0)), GRYC, 3)
    P = lambda M, v: (M @ np.array(v, float))[:3]
    return b.done(gp=P(G, [0, 0, 0, 1]), wp=P(W, [0, 0, 0, 1]), wa=P(W, [0, 1, 0, 0]), tp=P(W, [-.78, 2.1, 0, 1]),
                  ta=P(W, [0, 0, 1, 0]), tang=.5, tilt=.45, look=(-.4, 2.6, .4), rad=12.5)


class Overlay(W.QWidget):
    def __init__(self, cfg, inp):
        super().__init__()
        self.cfg, self.inp = cfg, inp
        self.state = {s: {"x": 0, "y": 0, "t": 0, "trig": False, "btn": [], "axes": []} for s, _ in SLOTS}
        self.setWindowFlags(Qt.WindowType.Tool | Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint |
                            Qt.WindowType.WindowTransparentForInput | Qt.WindowType.WindowDoesNotAcceptFocus)
        for a in (Qt.WidgetAttribute.WA_TranslucentBackground, Qt.WidgetAttribute.WA_ShowWithoutActivating):
            self.setAttribute(a)
        self.models, self._sig = {}, None
        self.t1 = QTimer(self, interval=16, timeout=self.poll); self.t1.start()
        self.t2 = QTimer(self, interval=500, timeout=self.force_top); self.t2.start()
        self.apply()

    def model(self, slot):
        if slot not in self.models: self.models[slot] = build_R() if slot == "R" else build_OT()
        return self.models[slot]

    def bh(self):
        return 226 if self.cfg.get("view", "3d") == "top" else BH

    def save(self):
        try: CFG_PATH.write_text(json.dumps(self.cfg, indent=2))
        except Exception: pass

    def active(self):
        a = [s for s, _ in SLOTS if self.cfg[s]["name"]]
        return a or [s for s, _ in SLOTS]

    def apply(self):
        c, sc, n = self.cfg, self.cfg["scale"], len(self.active())
        w = (n * BW + (n - 1) * GAP + 2 * PAD) * sc
        h = (self.bh() + (22 if c["grid"] else 0) + 2 * PAD) * sc
        scr = W.QApplication.screens(); g = scr[min(c["monitor"], len(scr) - 1)].geometry()
        m, w, h = c["margin"], int(w), int(h)
        x = g.left() + m if "left" in c["corner"] else g.right() - w - m + 1
        y = g.top() + m if "top" in c["corner"] else g.bottom() - h - m + 1
        self.setGeometry(x, y, w, h); self.setWindowOpacity(c["opacity"]); self.update()

    def poll(self):
        self.inp.pump()
        for s, _ in SLOTS:
            st, c, j = self.state[s], self.cfg[s], self.inp.find(self.cfg[s]["name"])
            if not j:
                st.update(x=0, y=0, t=0, trig=False, btn=[], axes=[]); continue
            n = j.get_numaxes(); ax = [j.get_axis(i) for i in range(n)]
            def v(i):
                a = c["axes"][i]; val = ax[a] if a < n else 0
                val = 0 if abs(val) < .03 else val
                return -val if c["inv"][i] else val
            st.update(x=v(0), y=v(1), t=v(2), axes=ax,
                      btn=[j.get_button(i) for i in range(min(j.get_numbuttons(), 64))])
            st["trig"] = bool(st["btn"] and st["btn"][0])
        sig = tuple((round(self.state[s]["x"], 3), round(self.state[s]["y"], 3), round(self.state[s]["t"], 3), tuple(self.state[s]["btn"]) if self.cfg["grid"] or True else ()) for s, _ in SLOTS)
        if sig != self._sig: self._sig = sig; self.update()

    def force_top(self):
        if sys.platform != "win32": return
        import ctypes
        u = ctypes.windll.user32; hwnd = int(self.winId())
        ex = u.GetWindowLongW(hwnd, -20)
        u.SetWindowLongW(hwnd, -20, ex | 0x08000000 | 0x80 | 0x20 | 0x80000)  # NOACTIVATE|TOOLWINDOW|TRANSPARENT|LAYERED
        u.SetWindowPos(hwnd, -1, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010 | 0x0040)

    def paintEvent(self, _):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        if self.cfg["backing"]:
            p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor(0, 0, 0, 120)); p.drawRoundedRect(self.rect(), 12, 12)
        p.scale(self.cfg["scale"], self.cfg["scale"]); x = PAD
        for s in self.active():
            p.save(); p.translate(x, PAD); v = self.cfg.get("view", "3d")
            if v == "3d":
                p.setClipRect(QRectF(0, 0, BW, BH)); self.model(s).draw(p, self.state[s], math.radians(self.cfg.get("yaw", 14)), math.radians(self.cfg.get("elev", 18))); p.setClipping(False)
            else: (draw_top if v == "top" else draw_device)(p, s, self.state[s])
            if self.cfg["grid"]:
                btn = self.state[s]["btn"] or [0] * 32
                for i, b in enumerate(btn[:64]):
                    p.setPen(Qt.PenStyle.NoPen); p.setBrush(LIT if b else GRY)
                    p.drawRect(QRectF((i % 32) * 6.8, self.bh() + 4 + (i // 32) * 8, 5.6, 6))
            p.restore(); x += BW + GAP


class Settings(W.QDialog):
    def __init__(self, ov):
        super().__init__(); self.ov = ov; self.rows = {}
        self.setWindowTitle("VKB Overlay - Setup"); self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True); lay = W.QVBoxLayout(self)
        for slot, title in SLOTS:
            box = W.QGroupBox(title); f = W.QFormLayout(box)
            dev = W.QComboBox(); f.addRow("Device", dev)
            axs = [W.QComboBox() for _ in range(3)]; invs = [W.QCheckBox("invert") for _ in range(3)]
            for i, n in enumerate(("Roll (X)", "Pitch (Y)", "Twist")):
                h = W.QHBoxLayout(); h.addWidget(axs[i]); h.addWidget(invs[i]); f.addRow(n, h)
                axs[i].currentIndexChanged.connect(lambda _, s=slot: self.collect(s))
                invs[i].toggled.connect(lambda _, s=slot: self.collect(s))
            live = W.QLabel(); live.setWordWrap(True); live.setMinimumWidth(380); f.addRow("Live", live)
            dev.currentIndexChanged.connect(lambda _, s=slot: self.dev_changed(s))
            lay.addWidget(box); self.rows[slot] = (dev, axs, invs, live)
        g = W.QGroupBox("Overlay"); f = W.QFormLayout(g)
        self.corner = W.QComboBox()
        for t in ("top-left", "top-right", "bottom-left", "bottom-right"): self.corner.addItem(t.replace("-", " ").title(), t)
        self.view = W.QComboBox(); self.view.addItem("3D model", "3d"); self.view.addItem("Top-down", "top"); self.view.addItem("Side", "side")
        self.yaw = W.QSlider(Qt.Orientation.Horizontal); self.yaw.setRange(-90, 90)
        self.elev = W.QSlider(Qt.Orientation.Horizontal); self.elev.setRange(5, 85)
        self.monitor = W.QComboBox(); self.monitor.addItems([f"Monitor {i + 1}" for i in range(len(W.QApplication.screens()))])
        self.margin = W.QSpinBox(); self.margin.setRange(0, 600)
        self.scale = W.QSlider(Qt.Orientation.Horizontal); self.scale.setRange(40, 250)
        self.opac = W.QSlider(Qt.Orientation.Horizontal); self.opac.setRange(20, 100)
        self.grid = W.QCheckBox("Show button lights under each stick"); self.back = W.QCheckBox("Dark backing panel")
        for lab, w in (("View", self.view), ("3D angle (left/right)", self.yaw), ("3D height (low/high)", self.elev), ("Corner", self.corner), ("Monitor", self.monitor), ("Margin (px)", self.margin),
                       ("Size", self.scale), ("Opacity", self.opac), ("", self.grid), ("", self.back)):
            f.addRow(lab, w)
        self.startup = W.QCheckBox("Open this Setup window every time the program starts")
        self.startup.setChecked(self.ov.cfg.get("startup_dialog", True)); f.addRow("", self.startup)
        self.startup.toggled.connect(lambda v: (self.ov.cfg.update(startup_dialog=v), self.ov.save()))
        lay.addWidget(g); self.load_global()
        for w, sig in ((self.view, "currentIndexChanged"), (self.yaw, "valueChanged"), (self.elev, "valueChanged"), (self.corner, "currentIndexChanged"), (self.monitor, "currentIndexChanged"), (self.margin, "valueChanged"),
                       (self.scale, "valueChanged"), (self.opac, "valueChanged"), (self.grid, "toggled"), (self.back, "toggled")):
            getattr(w, sig).connect(self.apply_global)
        row = W.QHBoxLayout(); rb = W.QPushButton("Refresh devices"); cb = W.QPushButton("Close")
        rb.clicked.connect(lambda: (self.ov.inp.rescan(), self.populate())); cb.clicked.connect(self.hide)
        row.addWidget(rb); row.addStretch(); row.addWidget(cb); lay.addLayout(row)
        self.populate(); QTimer(self, interval=100, timeout=self.live).start()

    def load_global(self):
        c = self.ov.cfg
        for w in (self.view, self.yaw, self.elev, self.corner, self.monitor, self.margin, self.scale, self.opac, self.grid, self.back): w.blockSignals(True)
        self.yaw.setValue(c.get("yaw", 14)); self.elev.setValue(c.get("elev", 18)); self.view.setCurrentIndex(max(0, self.view.findData(c["view"]))); self.corner.setCurrentIndex(max(0, self.corner.findData(c["corner"]))); self.monitor.setCurrentIndex(min(c["monitor"], self.monitor.count() - 1))
        self.margin.setValue(c["margin"]); self.scale.setValue(int(c["scale"] * 100)); self.opac.setValue(int(c["opacity"] * 100))
        self.grid.setChecked(c["grid"]); self.back.setChecked(c["backing"])
        for w in (self.view, self.yaw, self.elev, self.corner, self.monitor, self.margin, self.scale, self.opac, self.grid, self.back): w.blockSignals(False)

    def apply_global(self, *_):
        c = self.ov.cfg
        c.update(view=self.view.currentData(), yaw=self.yaw.value(), elev=self.elev.value(), corner=self.corner.currentData(), monitor=self.monitor.currentIndex(), margin=self.margin.value(),
                 scale=self.scale.value() / 100, opacity=self.opac.value() / 100, grid=self.grid.isChecked(), backing=self.back.isChecked())
        self.ov.apply(); self.ov.save()

    def populate(self):
        names = [j.get_name() for j in self.ov.inp.joys]
        for slot, (dev, *_r) in self.rows.items():
            c = self.ov.cfg[slot]; dev.blockSignals(True); dev.clear(); dev.addItem("(none)", "")
            for n in names: dev.addItem(n, n)
            if c["name"] and c["name"] not in names: dev.addItem(c["name"] + " (not connected)", c["name"])
            dev.setCurrentIndex(max(0, dev.findData(c["name"]))); dev.blockSignals(False); self.fill_axes(slot)

    def fill_axes(self, slot):
        _, axs, invs, _l = self.rows[slot]; c = self.ov.cfg[slot]
        j = self.ov.inp.find(c["name"]); n = max(j.get_numaxes(), 1) if j else 8
        for i in range(3):
            axs[i].blockSignals(True); invs[i].blockSignals(True); axs[i].clear()
            axs[i].addItems([f"Axis {k}" for k in range(n)]); axs[i].setCurrentIndex(min(c["axes"][i], n - 1))
            invs[i].setChecked(c["inv"][i]); axs[i].blockSignals(False); invs[i].blockSignals(False)

    def dev_changed(self, slot):
        self.ov.cfg[slot]["name"] = self.rows[slot][0].currentData() or ""
        self.fill_axes(slot); self.collect(slot); self.ov.apply()

    def collect(self, slot):
        _, axs, invs, _l = self.rows[slot]; c = self.ov.cfg[slot]
        c["axes"] = [max(0, a.currentIndex()) for a in axs]; c["inv"] = [i.isChecked() for i in invs]; self.ov.save()

    def live(self):
        if not self.isVisible(): return
        for slot, (_d, _a, _i, lab) in self.rows.items():
            st = self.ov.state[slot]
            if not st["axes"]: lab.setText("(no device selected / not connected)"); continue
            ax = "  ".join(f"A{i}:{v:+.2f}" for i, v in enumerate(st["axes"][:10]))
            bt = ",".join(str(i + 1) for i, b in enumerate(st["btn"]) if b)
            lab.setText(f"{ax}\nButtons down: {bt or '-'}")


def main():
    app = W.QApplication(sys.argv); app.setQuitOnLastWindowClosed(False)
    cfg, inp = load_cfg(), Input(); ov = Overlay(cfg, inp); ov.show()
    dlg = Settings(ov)
    pm = QPixmap(32, 32); pm.fill(Qt.GlobalColor.transparent)
    q = QPainter(pm); q.setRenderHint(QPainter.RenderHint.Antialiasing); q.setBrush(BODY); q.setPen(QPen(LGRY, 2))
    q.drawRoundedRect(8, 4, 16, 18, 5, 5); q.drawRect(4, 22, 24, 6); q.end()
    tray = W.QSystemTrayIcon(QIcon(pm)); menu = W.QMenu()
    def open_setup():
        dlg.populate(); dlg.show(); dlg.raise_(); dlg.activateWindow()
    menu.addAction("Setup...  (Ctrl+Alt+S)", open_setup)
    menu.addAction("Show / hide overlay", lambda: ov.setVisible(not ov.isVisible()))
    menu.addSeparator(); menu.addAction("Quit", app.quit)
    tray.setContextMenu(menu); tray.setToolTip("VKB Overlay - click for Setup"); tray.show()
    tray.activated.connect(lambda r: open_setup() if r in (W.QSystemTrayIcon.ActivationReason.Trigger, W.QSystemTrayIcon.ActivationReason.DoubleClick) else None)
    tray.showMessage("VKB Overlay", "Running. Press Ctrl+Alt+S (works in-game) or click the tray icon for Setup.", QIcon(pm), 7000)
    if cfg.get("startup_dialog", True) or not (cfg["L"]["name"] or cfg["R"]["name"]): open_setup()
    if sys.platform == "win32":
        import ctypes
        gk, held = ctypes.windll.user32.GetAsyncKeyState, {"d": False}
        def hotkey():
            d = bool(gk(0x11) & 0x8000 and gk(0x12) & 0x8000 and gk(0x53) & 0x8000)  # Ctrl+Alt+S
            if d and not held["d"]: open_setup()
            held["d"] = d
        ht = QTimer(interval=80, timeout=hotkey); ht.start()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
