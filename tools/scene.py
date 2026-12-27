"""Drawing of the house, the cable, the machine and the person. Coordinates are pixels of the finished picture."""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONTS = Path(__file__).parent / "style/fonts"
SS = 2
INK, RED, GREEN, YELLOW = (34, 34, 48), (208, 32, 32), (26, 140, 70), (244, 206, 60)
WALL, FLOOR, SKY, LAWN = (252, 246, 232), (206, 170, 122), (214, 234, 244), (150, 196, 112)
BODY = (224, 60, 140)


def font(size: int, bold=True):
    return ImageFont.truetype(str(FONTS / f"LiberationSans-{'Bold' if bold else 'Regular'}.ttf"), size * SS)


class Paper:
    """PIL drawing with two times the pixels, made smaller at the end, so edges are smooth."""

    def __init__(self, w, h, bg):
        self.im = Image.new("RGB", (w * SS, h * SS), bg)
        self.d = ImageDraw.Draw(self.im)
        self.size = (w, h)

    def rect(self, x0, y0, x1, y1, fill, outline=None, r=0, w=3):
        self.d.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], r * SS, fill, outline, w * SS if outline else 0)

    def line(self, pts, fill, w=5):
        p = [(x * SS, y * SS) for x, y in pts]
        self.d.line(p, fill, round(w * SS), joint="curve")
        for x, y in (p[0], p[-1]):
            r = w * SS / 2
            self.d.ellipse([x - r, y - r, x + r, y + r], fill)

    def circle(self, x, y, r, fill, outline=None, w=3):
        self.d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill, outline, w * SS if outline else 0)

    def poly(self, pts, fill):
        self.d.polygon([(x * SS, y * SS) for x, y in pts], fill)

    def text(self, x, y, s, size=22, fill=INK, anchor="la", bold=True):
        self.d.text((x * SS, y * SS), s, fill, font(size, bold), anchor)

    def done(self) -> Image.Image:
        return self.im.resize(self.size, Image.LANCZOS)


def along(pts, s):
    """Point at the distance s on a broken line."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:], strict=False):
        n = math.hypot(x1 - x0, y1 - y0)
        if s <= n:
            return x0 + (x1 - x0) * s / n, y0 + (y1 - y0) * s / n
        s -= n
    return None


def flow(p: Paper, pts, color, phase, step=34, r=5):
    """Dots that travel along a wire. phase 0 to 1 moves them by one step."""
    s = phase % 1 * step
    while (q := along(pts, s)) is not None:
        p.circle(*q, r + 2, (255, 255, 255))
        p.circle(*q, r, color)
        s += step


def striped(p: Paper, pts, w=6):
    """Protective wire, green and yellow."""
    p.line(pts, GREEN, w)
    s = 8
    while (a := along(pts, s)) and (b := along(pts, s + 7)):
        p.line([a, b], YELLOW, w - 1.5)
        s += 20


def device(p: Paper, x, y, name, on, tripped=False, present=True, w=74):
    """One module of the distribution board with its lever."""
    if not present:
        p.rect(x, y, x + w, y + 118, (232, 232, 232), (170, 170, 170), 5, 2)
        p.text(x + w / 2, y + 48, "no", 18, (130, 130, 130), "mm")
        p.text(x + w / 2, y + 70, "RCD", 18, (130, 130, 130), "mm")
        return
    p.rect(x, y, x + w, y + 118, (255, 255, 255), RED if tripped else INK, 5, 5 if tripped else 2)
    p.text(x + w / 2, y + 18, name, 20, INK, "mm")
    p.rect(x + w / 2 - 15, y + 36, x + w / 2 + 15, y + 92, (70, 74, 88), None, 4)
    ly = y + 40 if on else y + 66
    p.rect(x + w / 2 - 12, ly, x + w / 2 + 12, ly + 22, (60, 190, 90) if on else RED, None, 3)
    p.text(x + w / 2, y + 105, "I ON" if on else "O OFF", 13, INK, "mm")


def spark(p: Paper, x, y, k):
    for i in range(10):
        a = i * 0.628 + k
        r = 26 if (i + int(k * 3)) % 2 else 14
        p.line([(x + 6 * math.cos(a), y + 6 * math.sin(a)), (x + r * math.cos(a), y + r * math.sin(a))],
               (255, 190, 30) if i % 2 else (255, 110, 20), 4)


def person(p: Paper, x, y, alarm=0.0, left=None, right=None):
    """Standing on the lawn at (x, y), the hands reach the points left and right."""
    shirt = tuple(round(a + (b - a) * alarm) for a, b in zip((40, 92, 170), (214, 40, 60), strict=True))
    skin = (238, 190, 150)
    p.line([(x - 14, y - 8), (x - 10, y - 86)], (52, 56, 84), 20)
    p.line([(x + 14, y - 8), (x + 10, y - 86)], (52, 56, 84), 20)
    p.rect(x - 30, y - 10, x - 4, y, (40, 30, 30), None, 4)
    p.rect(x + 4, y - 10, x + 30, y, (40, 30, 30), None, 4)
    for hand, side in ((left, -1), (right, 1)):
        elbow = ((x + side * 20 + hand[0]) / 2, (y - 158 + hand[1]) / 2 + 14)
        p.line([(x + side * 20, y - 160), elbow], shirt, 17)
        p.line([elbow, hand], skin, 12)
        p.circle(*hand, 9, skin)
    p.rect(x - 28, y - 176, x + 28, y - 80, shirt, None, 14)
    p.circle(x, y - 204, 25, skin)
    p.d.pieslice([(x - 26) * SS, (y - 231) * SS, (x + 26) * SS, (y - 179) * SS], 180, 360, (74, 48, 34))
    p.circle(x - 8, y - 201, 3, INK)
    p.circle(x + 8, y - 201, 3, INK)
    if alarm > .5:
        p.circle(x, y - 189, 5, INK)
    else:
        p.line([(x - 6, y - 190), (x + 6, y - 190)], INK, 2)


def house(state: dict) -> Image.Image:
    """state: reel, rcd (None, True, False: missing, on, off), breaker on, amps, volts, milliamps, phase, cut."""
    W, H = 1640, 440
    p = Paper(W, H, SKY)
    live, k = state["amps"] > 0, state["phase"]
    p.rect(0, 0, 836, H, WALL)
    p.rect(0, 392, 836, H, FLOOR)
    p.rect(850, 392, W, H, LAWN)
    p.rect(836, 0, 856, H, (176, 98, 74))
    for y in range(0, H, 22):
        p.line([(836, y), (856, y)], (216, 150, 124), 2)
    p.text(24, 14, "HOUSE", 17, (150, 130, 100))
    p.text(876, 14, "GARDEN", 17, (90, 130, 160))
    # supply and board
    p.rect(96, 52, 318, 262, (222, 226, 232), INK, 8, 3)
    p.text(236, 70, "distribution board", 16, INK, "mm")
    on, rcd = state["breaker"], state["rcd"]
    lwire = [(0, 84), (150, 84), (150, 112)]
    out = [(150, 226), (150, 300), (800, 300)]
    if rcd is not None:
        out = [(150, 226), (150, 240), (203, 240), (203, 98), (256, 98), (256, 226), (256, 300), (800, 300)]
    p.line(lwire, (120, 72, 40), 7)
    p.line(out, (120, 72, 40), 7)
    bar = [(800, 326), (60, 326), (60, 150), (0, 150)]
    striped(p, bar, 7)
    p.text(8, 60, "L", 18, (120, 72, 40))
    p.text(8, 164, "PEN", 16, GREEN)
    p.text(480, 268, "circuit 8: 50 m, 2.5 mm²", 21, INK, "mm")
    # the metal grate in the garden is bonded to the bar
    bond = [(1195, 404), (1195, 420), (60, 420), (60, 326)]
    striped(p, bond, 5)
    p.text(480, 404, "the metal grate in the garden is bonded to the same bar", 16, (90, 70, 40), "mm", False)
    # socket
    p.rect(780, 282, 836, 344, (255, 255, 255), INK, 6, 3)
    p.circle(808, 313, 17, (226, 226, 226), INK, 2)
    # reel or cable, then along the lawn behind the person to the machine
    end_l, end_pe = [(1284, 366), (1322, 330), (1376, 330)], [(1288, 380), (1326, 354)]
    if state["reel"]:
        cx, cy = 985, 312
        a_l, a_pe = [(836, 306), (cx - 40, 306)], [(836, 322), (cx - 40, 322)]
        p.line([(cx - 52, 392), (cx, 300), (cx + 52, 392)], (60, 60, 70), 8)
        p.circle(cx, cy, 66, (236, 120, 30), INK, 3)
        p.circle(cx, cy, 52, (60, 60, 70))
        for r in (46, 38, 30):
            p.circle(cx, cy, r, (246, 150, 60), (190, 90, 20), 2)
        p.circle(cx, cy, 18, (240, 240, 240), INK, 2)
        b_l, b_pe = [(cx + 40, 316), (1072, 366), *end_l], [(cx + 40, 332), (1066, 380), *end_pe]
        p.text(cx, 222, "reel: 50 m, 1.5 mm²", 20, INK, "mm")
        l_run, pe_run = a_l + b_l, b_pe[::-1] + a_pe[::-1]
        for q in (a_l, b_l):
            p.line(q, (120, 72, 40), 6)
        striped(p, a_pe, 6)
        if state["cut"]:
            striped(p, [*b_pe[:2], (1084, 380)], 6)
            striped(p, [(1118, 380), *end_pe], 6)
            p.text(1101, 379, "x", 34, RED, "mm")
            p.text(1124, 344, "wire broken", 16, RED, "mm")
        else:
            striped(p, b_pe, 6)
    else:
        l_run, pe_run = [(836, 306), (900, 306), (944, 366), *end_l], [(836, 322), (890, 322), (932, 380), *end_pe][::-1]
        p.line(l_run, (120, 72, 40), 6)
        striped(p, pe_run[::-1], 6)
    # machine: pressure washer with a metal case
    p.line([(1472, 250), (1504, 236), (1510, 250)], (60, 60, 70), 9)
    hot = min(1.0, state["volts"] / 120)
    case = tuple(round(a + (b - a) * hot) for a, b in zip((176, 184, 196), (255, 120, 90), strict=True))
    p.rect(1310, 240, 1484, 376, case, INK, 12, 4)
    p.circle(1350, 376, 20, (50, 50, 58), (20, 20, 20), 2)
    p.circle(1444, 376, 20, (50, 50, 58), (20, 20, 20), 2)
    p.circle(1410, 318, 34, (236, 238, 242), INK, 3)
    p.text(1410, 318, "M", 26, INK, "mm")
    p.line(end_l[1:], (120, 72, 40), 6)
    striped(p, [(1312, 364), (1326, 354)], 6)
    p.circle(1328, 354, 6, INK)
    p.text(1397, 262, "metal case", 16, INK, "mm")
    # grate
    p.rect(1124, 392, 1266, 406, (150, 160, 172), INK, 3, 2)
    for x in range(1136, 1260, 14):
        p.line([(x, 396), (x, 402)], INK, 4)
    if live:
        step = 34 if state["amps"] > 1 else 110
        flow(p, lwire + out + l_run, RED, k, step)
        if not state["cut"]:
            flow(p, pe_run + bar, (20, 90, 200), k, step)
        spark(p, 1346, 340, k * 3)
    # the left hand of the person is on the case, the feet are on the grate
    alarm = min(1, state["milliamps"] / 60)
    hand = (1312, 268)
    person(p, 1195, 392, alarm, (1128, 176) if alarm > .5 else (1150, 292), hand)
    if live:
        flow(p, [hand, (1258, 252), (1212, 232), (1195, 262), (1195, 312), (1204, 392), *bond[1:]], BODY, k, 40, 5)
    device(p, 113, 112, "B16", on, tripped=not on)
    device(p, 219, 112, "30 mA", rcd is not False, tripped=rcd is False, present=rcd is not None)
    # numbers
    for x, y, big, small, col in ((890, 74, state["amps_text"], "in the phase wire", RED),
                                  (1100, 74, f"{state['volts']:.0f} V", "on the case", (196, 90, 20)),
                                  (1290, 74, f"{state['milliamps']:.0f} mA", "through the person", BODY)):
        p.text(x, y, big, 50, col if live else (120, 130, 140), "lm")
        p.text(x + 2, y + 38, small, 17, INK, "lm", False)
    return p.done()
