#!/usr/bin/env python3
"""THE WORLD TODAY - Sunday 6 December 2026.

A pure-stdlib Python program that draws one 1024x1024 PNG summing up the
world news of Sunday 6 December 2026: a broadsheet front page with a
masthead, two lead stories, a world map with numbered pins, six featured
stories, a day-in-numbers rail and an "also today" strip.

Deterministic: no network, no clock, no randomness. Both runs write the
same bytes. Writes to $MAKEFUN_OUTPUT_DIR/entry.png, else /output/entry.png
when that directory exists, else out/entry.png.
"""
import binascii
import math
import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 232)
INK = (20, 20, 20)
INK_SOFT = (60, 58, 52)
RED = (178, 32, 44)
NAVY = (27, 58, 92)
SEA = (186, 208, 224)
LAND = (214, 200, 160)
LAND2 = (198, 186, 148)
GOLD = (176, 132, 40)
GREY = (120, 116, 108)
LIGHT = (232, 226, 210)
DARK = (30, 30, 34)
FLAME = (232, 110, 30)
FLAME2 = (246, 178, 60)
SKY = (52, 68, 88)

# ------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, '#' = ink.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '<': ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
    '>': ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
}


def text_w(s, scale):
    """Width in pixels of string s at the given scale."""
    return len(s) * 6 * scale - scale


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                self.px[i], self.px[i + 1], self.px[i + 2] = c
                i += 3

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            x = round(x0 + (x1 - x0) * i / n)
            y = round(y0 + (y1 - y0) * i / n)
            self.rect(x - t // 2, y - t // 2, t, t, c)

    def disc(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def ring(self, cx, cy, r, c, t=2):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, t, 1, c)
            self.rect(cx + dx - t + 1, cy + dy, t, 1, c)
        for dx in range(-r, r + 1):
            dy = int((r * r - dx * dx) ** 0.5)
            self.rect(cx + dx, cy - dy, 1, t, c)
            self.rect(cx + dx, cy + dy - t + 1, 1, t, c)

    def poly(self, pts, c):
        """Even-odd scanline fill of a polygon given as [(x, y), ...]."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.rect(int(xs[k]), y, max(1, int(xs[k + 1]) - int(xs[k])), 1, c)

    def text(self, x, y, s, scale, c, align="left"):
        if align == "center":
            x -= text_w(s, scale) // 2
        elif align == "right":
            x -= text_w(s, scale)
        for ch in s:
            g = FONT.get(ch.upper(), FONT['?'])
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == '1':
                        self.rect(x + col * scale, y + r * scale,
                                  scale, scale, c)
            x += 6 * scale
        return x

    def wrap(self, x, y, maxw, s, scale, c, lh=None):
        """Word-wrap text; returns y after the last line."""
        if lh is None:
            lh = 9 * scale
        words = s.split(" ")
        line = ""
        for wd in words:
            trial = (line + " " + wd).strip()
            if text_w(trial, scale) <= maxw or not line:
                line = trial
            else:
                self.text(x, y, line, scale, c)
                y += lh
                line = wd
        if line:
            self.text(x, y, line, scale, c)
            y += lh
        return y


def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))

# ------------------------------------------------------- lead scene art
def draw_fort_hood(cv, x, y, w, h):
    """Dawn at a Texas Army post: flagpole, base wall, five rifles."""
    cv.rect(x, y, w, h, (233, 224, 200))
    # sky band
    cv.rect(x, y, w, h // 2, (222, 214, 196))
    # sun low on the horizon
    cv.disc(x + w - 70, y + h // 2 - 14, 26, FLAME2)
    cv.disc(x + w - 70, y + h // 2 - 14, 18, FLAME)
    # ground
    cv.rect(x, y + h // 2, w, h - h // 2, (178, 164, 138))
    cv.rect(x, y + h // 2, w, 3, INK)
    # base wall
    cv.rect(x + 18, y + h // 2 - 26, w - 36, 26, (120, 110, 92))
    cv.rect(x + 18, y + h // 2 - 30, w - 36, 4, INK)
    # flagpole + US flag (stylised: stripes + blue canton)
    cv.vline(x + 46, y + 8, h // 2 + 6, INK, 3)
    for i in range(7):
        cv.rect(x + 52, y + 10 + i * 5, 64, 3,
                RED if i % 2 == 0 else (247, 243, 232))
    cv.rect(x + 52, y + 10, 26, 18, NAVY)
    # five rifles standing upright in a row (firing squad)
    for i in range(5):
        rx = x + 150 + i * 44
        cv.line(rx, y + h - 8, rx + 6, y + h // 2 + 8, INK, 3)
        cv.line(rx + 6, y + h // 2 + 8, rx + 6, y + h // 2 + 2, INK, 3)
        cv.line(rx - 2, y + h - 8, rx + 14, y + h - 8, INK, 3)
    cv.text(x + 14, y + h - 24, "FORT HOOD, TEXAS", 1, INK_SOFT)


def draw_tunnel_fire(cv, x, y, w, h):
    """Expressway tunnel at night, truck ablaze inside."""
    cv.rect(x, y, w, h, (24, 22, 26))
    # tunnel mouth: arch polygon (upper half of an ellipse + straight sides)
    cx, cy = x + w // 2, y + h - 8
    rx, ry = w // 2 - 10, h - 26
    # arch from sampled upper-half ellipse points
    pts = [(cx - rx, cy)]
    for i in range(25):
        t = math.pi * i / 24
        pts.append((cx - int(rx * math.cos(t)), cy - int(ry * math.sin(t))))
    pts.append((cx + rx, cy))
    cv.poly(pts, (52, 44, 40))
    # inner glow arch, smaller
    rx2, ry2 = rx - 26, ry - 22
    pts2 = [(cx - rx2, cy)]
    for i in range(25):
        t = math.pi * i / 24
        pts2.append((cx - int(rx2 * math.cos(t)), cy - int(ry2 * math.sin(t))))
    pts2.append((cx + rx2, cy))
    cv.poly(pts2, (88, 60, 36))
    # arch outline
    for i in range(24):
        t0, t1 = math.pi * i / 24, math.pi * (i + 1) / 24
        cv.line(cx - int(rx * math.cos(t0)), cy - int(ry * math.sin(t0)),
                cx - int(rx * math.cos(t1)), cy - int(ry * math.sin(t1)),
                (140, 130, 116), 3)
    # road
    cv.poly([(x + 20, y + h), (x + w - 20, y + h),
             (x + w // 2 + 26, y + h - 52), (x + w // 2 - 26, y + h - 52)],
            (70, 66, 60))
    cv.rect(x + w // 2 - 2, y + h - 46, 4, 40, (220, 200, 90))
    # truck silhouette, parked on the road near the bottom of the scene
    tx, ty = x + w // 2 - 78, y + h - 48
    cv.rect(tx, ty, 156, 44, (16, 14, 14))
    cv.rect(tx + 118, ty - 16, 38, 60, (16, 14, 14))
    cv.rect(tx + 122, ty - 12, 30, 16, (120, 140, 160))
    # flames licking the truck, kept inside the scene box
    for (fx, fy, fr, col) in [
            (tx + 30, ty - 4, 18, FLAME), (tx + 60, ty - 10, 22, FLAME2),
            (tx + 92, ty - 6, 16, FLAME), (tx + 60, ty - 2, 11, (250, 220, 120)),
            (tx + 130, ty - 16, 10, FLAME)]:
        cv.disc(fx, fy, fr, col)
    # smoke rising inside the arch
    for (sx, sy, sr) in [(tx + 40, ty - 30, 12), (tx + 70, ty - 38, 14),
                         (tx + 100, ty - 32, 11), (tx + 60, ty - 44, 9)]:
        cv.disc(sx, sy, sr, (96, 92, 88))
    cv.text(x + 14, y + h - 24, "FUJIAN, CHINA", 1, (200, 192, 176))


# ------------------------------------------------------------- world map
def lonlat_to_xy(lon, lat, mx, my, mw, mh):
    return (mx + int((lon + 170) / 360.0 * mw),
            my + int((75 - lat) / 130.0 * mh))


NA = [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80),
      (-80, 73), (-75, 72), (-70, 62), (-65, 60), (-55, 52), (-60, 47),
      (-70, 44), (-75, 39), (-80, 32), (-81, 26), (-84, 30), (-90, 29),
      (-97, 26), (-97, 16), (-94, 17), (-87, 13), (-83, 9), (-79, 9),
      (-83, 15), (-90, 14), (-97, 16), (-105, 20), (-110, 23), (-114, 28),
      (-117, 33), (-124, 40), (-124, 48), (-130, 55), (-140, 60),
      (-155, 58), (-165, 60), (-168, 66)]
SA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
      (-70, -23), (-70, -30), (-73, -37), (-73, -44), (-74, -52),
      (-70, -55), (-66, -55), (-68, -50), (-65, -45), (-62, -40),
      (-58, -34), (-52, -32), (-48, -28), (-41, -23), (-39, -17),
      (-35, -9), (-35, -6), (-40, -3), (-44, -2), (-50, 0), (-53, 4),
      (-58, 6), (-62, 9), (-68, 11), (-72, 12), (-77, 8)]
AF = [(-17, 15), (-17, 21), (-15, 27), (-10, 31), (-5, 35), (0, 36),
      (10, 37), (11, 34), (20, 32), (25, 32), (30, 31), (32, 31),
      (35, 28), (34, 27), (37, 22), (39, 18), (43, 12), (48, 11),
      (51, 11), (44, 5), (42, 0), (40, -5), (40, -10), (36, -18),
      (33, -26), (28, -33), (20, -35), (17, -32), (15, -27), (13, -18),
      (12, -12), (9, -1), (9, 4), (4, 6), (-8, 5), (-13, 8), (-17, 12)]
EU = [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48),
      (-2, 49), (0, 51), (3, 53), (8, 57), (10, 59), (5, 60), (5, 62),
      (10, 64), (13, 68), (18, 70), (25, 71), (30, 70), (35, 68),
      (40, 68), (45, 68), (50, 69), (55, 68), (60, 69), (65, 68),
      (70, 72), (75, 72), (80, 73), (90, 75), (100, 76), (110, 74),
      (120, 73), (130, 72), (140, 72), (150, 70), (160, 70), (170, 67),
      (178, 65), (178, 62), (170, 60), (162, 58), (158, 52), (155, 50),
      (150, 45), (142, 45), (140, 40), (135, 35), (130, 33), (127, 35),
      (126, 38), (122, 39), (120, 35), (122, 31), (120, 28), (118, 25),
      (110, 21), (108, 18), (105, 9), (103, 7), (100, 6), (98, 10),
      (95, 15), (92, 21), (89, 22), (86, 20), (80, 15), (77, 8),
      (75, 12), (72, 20), (68, 23), (66, 25), (62, 25), (58, 25),
      (56, 26), (57, 22), (59, 23), (55, 17), (52, 15), (48, 14),
      (44, 13), (42, 15), (39, 20), (37, 24), (35, 29), (34, 31),
      (36, 36), (30, 36), (27, 37), (26, 38), (23, 36), (22, 37),
      (19, 40), (15, 44), (12, 45), (8, 44), (3, 42), (0, 40),
      (-2, 37), (-6, 36), (-9, 37), (-10, 36)]
AU = [(113, -22), (114, -30), (115, -35), (118, -35), (124, -33),
      (129, -32), (132, -32), (135, -35), (137, -35), (140, -38),
      (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
      (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
      (132, -12), (130, -13), (126, -14), (122, -17), (118, -20),
      (113, -22)]


def draw_map(cv, mx, my, mw, mh):
    cv.rect(mx, my, mw, mh, SEA)
    for pts, col in [(NA, LAND), (SA, LAND), (AF, LAND), (EU, LAND),
                     (AU, LAND2)]:
        cv.poly([lonlat_to_xy(lo, la, mx, my, mw, mh) for lo, la in pts],
                col)
    # small islands: UK, Japan, Indonesia, New Zealand
    for (lo, la, r) in [(-2, 54, 4), (139, 38, 5), (113, -2, 5),
                        (121, -3, 4), (131, -3, 4), (172, -41, 4)]:
        cx, cy = lonlat_to_xy(lo, la, mx, my, mw, mh)
        cv.disc(cx, cy, r, LAND2)
    # equator + tropic hints
    _, eqy = lonlat_to_xy(0, 0, mx, my, mw, mh)
    for x in range(mx, mx + mw, 8):
        cv.set(x, eqy, (150, 170, 185))
    # (num, lon, lat, display dlon, display dlat): the Gulf cluster
    # (Reko Diq, Riyadh, Hormuz) is spread apart so the badges do not
    # overlap; a small dot marks each true spot with a leader line.
    pins = [
        (1, -97, 31, 0, 0),    # Fort Hood, Texas
        (2, 118, 26, 0, 0),    # Fujian, China
        (3, 62, 29, 7, 7),     # Reko Diq, Pakistan
        (4, 47, 25, -4, -5),   # Riyadh, Saudi Arabia
        (5, 30, 50, 0, 0),     # Kyiv, Ukraine
        (6, 56, 26, 6, -3),    # Strait of Hormuz
        (7, -77, 39, 0, 0),    # Washington DC
    ]
    out = []
    for num, lo, la, dlo, dla in pins:
        tx, ty = lonlat_to_xy(lo, la, mx, my, mw, mh)
        cx, cy = lonlat_to_xy(lo + dlo, la + dla, mx, my, mw, mh)
        if dlo or dla:
            cv.disc(tx, ty, 3, RED)
            cv.line(tx, ty, cx, cy, INK, 1)
        cv.disc(cx, cy, 10, RED)
        cv.ring(cx, cy, 10, INK, 2)
        cv.text(cx - 3, cy - 7, str(num), 2, (255, 255, 255))
        out.append((num, cx, cy))
    return out

# ---------------------------------------------------------- small icons
def icon_rocket(cv, x, y, s, c):
    cv.poly([(x + 8 * s, y), (x + 12 * s, y + 8 * s), (x + 10 * s, y + 16 * s),
             (x + 6 * s, y + 16 * s), (x + 4 * s, y + 8 * s)], c)
    cv.disc(x + 8 * s, y + 6 * s, 2 * s, PAPER)
    cv.poly([(x + 4 * s, y + 14 * s), (x, y + 20 * s), (x + 5 * s, y + 16 * s)],
            c)
    cv.poly([(x + 12 * s, y + 14 * s), (x + 16 * s, y + 20 * s),
             (x + 11 * s, y + 16 * s)], c)
    cv.poly([(x + 6 * s, y + 16 * s), (x + 10 * s, y + 16 * s),
             (x + 8 * s, y + 22 * s)], FLAME)


def icon_jet(cv, x, y, s, c):
    cv.poly([(x, y + 8 * s), (x + 22 * s, y + 8 * s), (x + 26 * s, y + 11 * s),
             (x + 22 * s, y + 14 * s), (x, y + 14 * s)], c)
    cv.poly([(x + 10 * s, y + 8 * s), (x + 14 * s, y), (x + 16 * s, y + 8 * s)],
            c)
    cv.poly([(x + 10 * s, y + 14 * s), (x + 14 * s, y + 22 * s),
             (x + 16 * s, y + 14 * s)], c)
    cv.poly([(x + 22 * s, y + 8 * s), (x + 26 * s, y + 11 * s),
             (x + 22 * s, y + 14 * s)], FLAME)


def icon_star(cv, x, y, s, c):
    pts = []
    import math
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        r = 11 * s if i % 2 == 0 else 5 * s
        pts.append((x + 11 * s + int(r * math.cos(ang)),
                    y + 11 * s + int(r * math.sin(ang))))
    cv.poly(pts, c)


def icon_chip(cv, x, y, s, c):
    cv.rect(x + 4 * s, y + 4 * s, 14 * s, 14 * s, c)
    cv.rect(x + 8 * s, y + 8 * s, 6 * s, 6 * s, PAPER)
    for i in range(3):
        cv.rect(x + (6 + i * 5) * s, y, 2 * s, 4 * s, c)
        cv.rect(x + (6 + i * 5) * s, y + 18 * s, 2 * s, 4 * s, c)
        cv.rect(x, y + (6 + i * 5) * s, 4 * s, 2 * s, c)
        cv.rect(x + 18 * s, y + (6 + i * 5) * s, 4 * s, 2 * s, c)


def icon_lock(cv, x, y, s, c):
    cv.rect(x + 3 * s, y + 9 * s, 16 * s, 12 * s, c)
    cv.ring(x + 11 * s, y + 7 * s, 6 * s, c, 3)
    cv.disc(x + 11 * s, y + 15 * s, 2 * s, PAPER)


def icon_factory(cv, x, y, s, c):
    cv.rect(x + 2 * s, y + 10 * s, 18 * s, 11 * s, c)
    cv.poly([(x + 2 * s, y + 10 * s), (x + 6 * s, y + 4 * s),
             (x + 10 * s, y + 10 * s)], PAPER)
    cv.rect(x + 15 * s, y + 2 * s, 3 * s, 8 * s, c)
    cv.disc(x + 16 * s, y, 3 * s, GREY)


# ---------------------------------------------------------------- page
def build():
    cv = Canvas(W, H, PAPER)
    mx = 24
    # ---- masthead
    cv.hline(mx, 22, W - 48, INK, 4)
    cv.text(W // 2, 34, "THE WORLD TODAY", 9, INK, align="center")
    cv.hline(mx, 116, W - 48, RED, 3)
    cv.text(mx, 128, "SUNDAY, 6 DECEMBER 2026", 3, RED)
    cv.text(W - mx, 128, "ONE DAY. ONE PAGE. EVERY STORY.", 2, INK_SOFT,
            align="right")
    cv.hline(mx, 152, W - 48, INK, 2)

    # ---- two lead stories
    lead_y, lead_h = 164, 188
    lw = (W - 48 - 16) // 2
    # lead 1: Fort Hood
    cv.rect(mx, lead_y, lw, lead_h, LIGHT)
    draw_fort_hood(cv, mx + 2, lead_y + 2, lw - 4, 104)
    cv.text(mx + 10, lead_y + 112, "SAT", 2, RED)
    cv.text(mx + 54, lead_y + 112, "FORT HOOD SHOOTER EXECUTED", 2, INK)
    cv.wrap(mx + 10, lead_y + 134, lw - 20,
            "Nidal Hasan, who killed 13 in 2009, dies by firing squad "
            "at Fort Hood, Texas - the first U.S. military execution "
            "since 1961.", 2, INK_SOFT, lh=15)
    # lead 2: tunnel fire
    x2 = mx + lw + 16
    cv.rect(x2, lead_y, lw, lead_h, LIGHT)
    draw_tunnel_fire(cv, x2 + 2, lead_y + 2, lw - 4, 104)
    cv.text(x2 + 10, lead_y + 112, "FRI", 2, RED)
    cv.text(x2 + 54, lead_y + 112, "TUNNEL FIRE KILLS 26 IN CHINA", 2, INK)
    cv.wrap(x2 + 10, lead_y + 134, lw - 20,
            "A truck catches fire in the Jikeng tunnel in Fujian. "
            "26 people trapped inside are killed.", 2, INK_SOFT, lh=15)
    cv.hline(mx, lead_y + lead_h + 8, W - 48, INK, 2)

    # ---- map + legend
    map_y = 370
    map_w, map_h = 620, 190
    cv.text(mx, map_y, "WHERE THE DAY HAPPENED", 2, RED)
    cv.rect(mx, map_y + 22, map_w, map_h, SEA)
    draw_map(cv, mx, map_y + 22, map_w, map_h)
    cv.rect(mx, map_y + 22, map_w, 2, INK)
    cv.rect(mx, map_y + 22 + map_h - 2, map_w, 2, INK)
    cv.rect(mx, map_y + 22, 2, map_h, INK)
    cv.rect(mx + map_w - 2, map_y + 22, 2, map_h, INK)
    lx = mx + map_w + 16
    legend = [
        (1, "FORT HOOD, TEXAS", "Firing-squad execution"),
        (2, "FUJIAN, CHINA", "Tunnel blaze kills 26"),
        (3, "REKO DIQ, PAKISTAN", "Mine attack: 8 killed"),
        (4, "RIYADH", "Houthis threaten capital"),
        (5, "KYIV, UKRAINE", "600,000 Russian dead"),
        (6, "STRAIT OF HORMUZ", "F-16 down, pilot saved"),
        (7, "WASHINGTON", "Democrats hold 258 seats"),
    ]
    ly = map_y + 22
    for num, place, what in legend:
        cv.disc(lx + 12, ly + 8, 10, RED)
        cv.text(lx + 9, ly + 1, str(num), 2, (255, 255, 255))
        cv.text(lx + 28, ly, place, 2, INK)
        cv.text(lx + 28, ly + 14, what, 1, INK_SOFT)
        ly += 27
    cv.hline(mx, map_y + map_h + 32, W - 48, INK, 2)

    # ---- six featured stories
    fy = 602
    cv.text(mx, fy, "THE DAY IN SIX STORIES", 2, RED)
    feats = [
        ("HOUTHIS THREATEN RIYADH", "Saudi-led coalition launches a "
         "\"decisive response\" as Houthi missiles menace the Saudi "
         "capital.", icon_rocket),
        ("F-16 DOWN NEAR HORMUZ", "U.S. probes whether friendly fire "
         "downed the jet off Iran. Pilot rescued by drone boat.",
         icon_jet),
        ("600,000 RUSSIAN DEAD", "UK spy chief puts Russia's Ukraine "
         "death toll past 600,000 in nearly five years of war.",
         icon_star),
        ("NVIDIA DELAYS ITS 10-Q", "Chip giant cites control lapses; "
         "CEO Huang and an ex-executive face an inquiry.", icon_chip),
        ("AI FINDS A CRYPTO FLAW", "OpenAI and Anthropic warn of "
         "weaknesses in the maths behind internet encryption.",
         icon_lock),
        ("TSMC'S $265BN U.S. BET", "Fifth Arizona fab breaks ground "
         "with Trump, Cook and chip bosses in attendance.",
         icon_factory),
    ]
    col_w = (W - 48 - 32) // 3
    for i, (head, sub, icon) in enumerate(feats):
        cx0 = mx + (i % 3) * (col_w + 16)
        cy0 = fy + 24 + (i // 3) * 86
        icon(cv, cx0, cy0, 1, NAVY)
        cv.text(cx0 + 30, cy0, head, 2, INK)
        cv.wrap(cx0 + 30, cy0 + 18, col_w - 30, sub, 1, INK_SOFT, lh=12)
    cv.hline(mx, fy + 24 + 172 + 6, W - 48, INK, 2)

    # ---- day in numbers
    ny = 810
    cv.text(mx, ny, "THE DAY IN NUMBERS", 2, RED)
    nums = [("26", "killed in the Fujian tunnel fire"),
            ("600,000", "Russian troops killed, says UK spy chief"),
            ("8", "killed in the Pakistan mine attack"),
            ("258", "House seats: Democrats' biggest win since 1992"),
            ("300%", "Trump tariff warning to firms abroad")]
    nw = (W - 48) // 5
    for i, (n, label) in enumerate(nums):
        nx = mx + i * nw
        cv.text(nx + 6, ny + 24, n, 4, RED)
        cv.wrap(nx + 6, ny + 56, nw - 12, label, 1, INK_SOFT, lh=12)
        if i:
            cv.vline(nx, ny + 24, 64, GREY, 1)
    cv.hline(mx, ny + 96, W - 48, INK, 2)

    # ---- also today
    ay = 914
    cv.text(mx, ay, "ALSO TODAY", 2, RED)
    left = [
        "F1 FINALE: Hadjar on pole in Abu Dhabi; Antonelli already champion",
        "Mangione: \"not a hero\" - sorry in a letter to his judge",
        "Doha Forum: UN chief says a Hormuz deal is possible",
        "Gaza storm floods 12 displacement camps",
        "Nigeria village attacks kill at least 30",
        "Russian drones hit Kyiv; German embassy damaged",
    ]
    right = [
        "Waltz to be Trump's press secretary from 1 January",
        "China tests satellite missile interception - a first",
        "Kim ends state visit to China as Xi pledges support",
        "Spain: PP wins, forms a majority with Vox",
        "ICE shooting in San Antonio: man critical but stable",
        "Georgia v Texas for the SEC crown; Spurs v Arsenal",
    ]
    yy = ay + 22
    for i in range(6):
        cv.disc(mx + 4, yy + 4, 3, RED)
        cv.text(mx + 14, yy, left[i], 1, INK)
        cv.disc(mx + 500, yy + 4, 3, RED)
        cv.text(mx + 510, yy, right[i], 1, INK)
        yy += 12
    # ---- footer
    cv.hline(mx, 1006, W - 48, INK, 2)
    cv.text(W // 2, 1012, "THE WORLD TODAY  -  SUNDAY 6 DECEMBER 2026",
            1, INK_SOFT, align="center")
    return cv


def main():
    os.umask(0o022)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not outdir:
        outdir = "/output" if os.path.isdir("/output") else "out"
    os.makedirs(outdir, exist_ok=True)
    cv = build()
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes(cv))
    os.chmod(path, 0o644)
    print("wrote", path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
