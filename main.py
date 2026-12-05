#!/usr/bin/env python3
"""World in One Page: draws the front page of 5 December 2026 as one image.

A single self-contained program. Standard library only, no network.
Writes a deterministic 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png.
"""

import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (20, 22, 26)
RED = (178, 34, 28)
GRAY = (112, 106, 96)
GOLD = (206, 158, 40)
NIGHT = (15, 23, 46)
DUSK = (196, 84, 32)
SKY = (146, 188, 216)
SEA = (34, 84, 120)
GREEN = (52, 96, 58)
ORANGE = (232, 116, 28)
YELLOW = (240, 196, 60)
WHITE = (250, 248, 242)
SMOKE = (118, 112, 106)
STEEL = (150, 156, 164)
BLUE = (36, 58, 96)
PALE = (226, 214, 190)

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows of 5 bits, written as strings. One column of blank
# space follows every glyph, so the advance is 6 units.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def wrap(text, max_chars):
    """Greedy word wrap; retries tighter so the last line is never one
    short word (4 chars or fewer) on its own."""
    words = text.split(" ")
    for width in range(max_chars, max_chars - 6, -1):
        lines, cur = [], ""
        for wd in words:
            trial = wd if not cur else cur + " " + wd
            if len(trial) <= width:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        if len(lines) == 1 or len(lines[-1]) > 4 or " " in lines[-1]:
            return lines
    return lines


# ------------------------------------------------------------------ canvas
class Page:
    def __init__(self):
        self.px = bytearray(PAPER * W * H)

    def set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x0, y0, x1, y1, c):
        for y in range(max(0, y0), min(H, y1 + 1)):
            for x in range(max(0, x0), min(W, x1 + 1)):
                self.set(x, y, c)

    def hline(self, x0, x1, y, c, t=1):
        for yy in range(y, y + t):
            for x in range(x0, x1 + 1):
                self.set(x, yy, c)

    def vline(self, x, y0, y1, c, t=1):
        for xx in range(x, x + t):
            for y in range(y0, y1 + 1):
                self.set(xx, y, c)

    def frame(self, x0, y0, x1, y1, c, t=2):
        self.hline(x0, x1, y0, c, t)
        self.hline(x0, x1, y1 - t + 1, c, t)
        self.vline(x0, y0, y1, c, t)
        self.vline(x1 - t + 1, y0, y1, c, t)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            for a in range(-(t // 2), t // 2 + 1):
                for b in range(-(t // 2), t // 2 + 1):
                    self.set(x + a, y + b, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, c):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.set(x, y, c)

    def ring(self, cx, cy, r, c, t=2):
        for y in range(cy - r - t, cy + r + t + 1):
            for x in range(cx - r - t, cx + r + t + 1):
                d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                if r - t < d <= r:
                    self.set(x, y, c)

    def tri(self, ax, ay, bx, by, cx, cy, c):
        x0, x1 = min(ax, bx, cx), max(ax, bx, cx)
        y0, y1 = min(ay, by, cy), max(ay, by, cy)
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if den == 0:
            return
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                w1 = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / den
                w2 = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / den
                w3 = 1 - w1 - w2
                if w1 >= 0 and w2 >= 0 and w3 >= 0:
                    self.set(x, y, c)

    def glyph(self, ch, x, y, s, c):
        rows = FONT.get(ch, FONT["?"])
        for r in range(7):
            for col in range(5):
                if rows[r][col] == "1":
                    self.rect(x + col * s, y + r * s,
                              x + col * s + s - 1, y + r * s + s - 1, c)

    def text(self, s, x, y, scale, c):
        for ch in s.upper():
            self.glyph(ch, x, y, scale, c)
            x += 6 * scale

    def centred(self, s, cx, y, scale, c):
        self.text(s, cx - text_width(s, scale) // 2, y, scale, c)

    def burst(self, cx, cy, r, c):
        import math
        for k in range(8):
            ang = k * math.pi / 4
            ex = int(cx + r * math.cos(ang))
            ey = int(cy + r * math.sin(ang))
            self.line(cx, cy, ex, ey, c, 3)
        self.disc(cx, cy, max(2, r // 3), c)

# ---------------------------------------------------------------- pictures
# Every picture draws only inside its frame, keeping a 2px inner margin.


def pic_papua(p, x, y, w, h):
    """Burning town at dusk: orange sky, dark hills, houses with flames."""
    p.frame(x, y, x + w - 1, y + h - 1, INK)
    ix, iy = x + 2, y + 2
    iw, ih = w - 4, h - 4
    p.rect(ix, iy, ix + iw - 1, iy + ih // 3, (96, 42, 34))
    p.rect(ix, iy + ih // 3, ix + iw - 1, iy + 2 * ih // 3, DUSK)
    p.rect(ix, iy + 2 * ih // 3, ix + iw - 1, iy + ih - 1, (238, 172, 84))
    # low sun
    p.disc(ix + iw - 70, iy + 46, 22, YELLOW)
    p.ring(ix + iw - 70, iy + 46, 22, ORANGE, 3)
    # hills
    p.tri(ix, iy + ih - 1, ix + iw // 2, iy + ih // 2, ix + iw, iy + ih - 1,
          (44, 66, 44))
    p.tri(ix + iw // 3, iy + ih - 1, ix + 3 * iw // 4, iy + 3 * ih // 5,
          ix + iw - 1, iy + ih - 1, (30, 50, 34))
    # houses on the ridge
    houses = [(ix + 26, 96, 62), (ix + 150, 84, 54), (ix + 268, 100, 66),
              (ix + 372, 88, 56)]
    base = iy + ih - 58
    for hx, hw, hh in houses:
        p.rect(hx, base - hh, hx + hw, base, (232, 220, 196))
        p.frame(hx, base - hh, hx + hw, base, INK, 1)
        p.tri(hx - 6, base - hh, hx + hw // 2, base - hh - 26,
              hx + hw + 6, base - hh, (64, 32, 26))
        p.rect(hx + 8, base - 26, hx + 20, base - 12, (52, 40, 30))
        p.rect(hx + hw - 22, base - 26, hx + hw - 10, base - 12,
               (240, 200, 80))
    # flames on two roofs
    for fx, fy in [(ix + 52, base - 96), (ix + 296, base - 104)]:
        p.tri(fx - 14, fy + 22, fx, fy - 14, fx + 14, fy + 22, ORANGE)
        p.tri(fx - 7, fy + 22, fx, fy - 2, fx + 7, fy + 22, YELLOW)
    # smoke columns, kept inside the frame
    for sx, sy, sr in [(ix + 60, iy + 66, 12), (ix + 76, iy + 44, 16),
                       (ix + 306, iy + 58, 12), (ix + 322, iy + 36, 15)]:
        p.disc(sx, sy, sr, SMOKE)
        p.disc(sx + 8, sy + 6, sr - 4, (140, 134, 128))
    # birds
    for bx, by in [(ix + 130, iy + 30), (ix + 152, iy + 22),
                   (ix + 210, iy + 40)]:
        p.line(bx - 6, by, bx, by - 5, INK, 2)
        p.line(bx, by - 5, bx + 6, by, INK, 2)


def pic_riyadh(p, x, y, w, h):
    """Night sky over Riyadh: interceptor rising to meet a missile."""
    p.frame(x, y, x + w - 1, y + h - 1, INK)
    ix, iy = x + 2, y + 2
    iw, ih = w - 4, h - 4
    p.rect(ix, iy, ix + iw - 1, iy + ih - 1, NIGHT)
    for sx, sy in [(30, 12), (90, 22), (160, 8), (240, 18), (320, 10),
                   (400, 24), (440, 12), (200, 26), (360, 30)]:
        p.disc(ix + sx, iy + sy, 1, WHITE)
    p.disc(ix + 420, iy + 16, 7, (238, 232, 210))
    # skyline
    base = iy + ih - 1
    towers = [(0, 52, 46), (48, 34, 30), (84, 62, 40), (130, 28, 26),
              (164, 48, 36), (206, 30, 24), (240, 58, 44), (290, 36, 30),
              (330, 50, 38), (374, 30, 26), (406, 44, 34)]
    for tx, th, tw in towers:
        p.rect(ix + tx, base - th, ix + tx + tw, base, (28, 36, 62))
        for wy in range(base - th + 6, base - 4, 10):
            for wx in range(ix + tx + 5, ix + tx + tw - 3, 9):
                p.set(wx, wy, YELLOW)
    # tall pointed tower
    p.tri(ix + 226, base - 58, ix + 240, base - 78, ix + 254, base - 58,
          (28, 36, 62))
    # interceptor streak rising from the city
    p.line(ix + 120, base - 20, ix + 235, iy + 30, WHITE, 2)
    p.line(ix + 120, base - 20, ix + 150, base - 34, ORANGE, 3)
    # descending missile with red head
    p.line(ix + 330, iy + 8, ix + 246, iy + 26, (200, 60, 50), 2)
    p.disc(ix + 246, iy + 26, 3, RED)
    # intercept burst
    p.burst(ix + 238, iy + 28, 10, YELLOW)
    p.burst(ix + 238, iy + 28, 5, ORANGE)


def pic_kyiv(p, x, y, w, h):
    """Mourning in Kyiv: gold-domed church at dusk, candles in front."""
    p.frame(x, y, x + w - 1, y + h - 1, INK)
    ix, iy = x + 2, y + 2
    iw, ih = w - 4, h - 4
    p.rect(ix, iy, ix + iw - 1, iy + ih - 1, (72, 82, 108))
    p.rect(ix, iy + ih - 26, ix + iw - 1, iy + ih - 1, (40, 44, 56))
    for sx, sy in [(24, 10), (80, 20), (420, 12), (360, 22), (300, 8)]:
        p.disc(ix + sx, iy + sy, 1, WHITE)
    cx = ix + iw // 2
    base = iy + ih - 26
    # church body
    p.rect(cx - 58, base - 34, cx + 58, base, WHITE)
    p.frame(cx - 58, base - 34, cx + 58, base, INK, 1)
    p.rect(cx - 74, base - 22, cx - 58, base, WHITE)
    p.frame(cx - 74, base - 22, cx - 58, base, INK, 1)
    p.rect(cx + 58, base - 22, cx + 74, base, WHITE)
    p.frame(cx + 58, base - 22, cx + 74, base, INK, 1)
    # drum and gold dome (kept below the frame's inner top edge)
    p.rect(cx - 16, base - 44, cx + 16, base - 34, WHITE)
    p.frame(cx - 16, base - 44, cx + 16, base - 34, INK, 1)
    p.disc(cx, base - 44, 12, GOLD)
    p.ring(cx, base - 44, 12, INK, 1)
    p.vline(cx, base - 58, base - 54, GOLD, 2)
    p.hline(cx - 5, cx + 5, base - 56, GOLD, 2)
    # arched windows
    for wx in (cx - 44, cx - 8, cx + 30):
        p.rect(wx, base - 26, wx + 12, base - 8, (52, 66, 96))
        p.frame(wx, base - 26, wx + 12, base - 8, INK, 1)
    # candles with flames
    for kx in (ix + 60, ix + 110, ix + iw - 110, ix + iw - 60):
        p.rect(kx, base + 6, kx + 8, base + 22, WHITE)
        p.frame(kx, base + 6, kx + 8, base + 22, INK, 1)
        p.tri(kx + 1, base + 6, kx + 4, base - 4, kx + 7, base + 6, ORANGE)
        p.tri(kx + 2, base + 6, kx + 4, base, kx + 6, base + 6, YELLOW)
    # black ribbon
    p.line(ix + 150, iy + ih - 8, ix + 200, iy + ih - 8, INK, 4)
    p.tri(ix + 200, iy + ih - 12, ix + 212, iy + ih - 8, ix + 200,
          iy + ih - 4, INK)


def pic_bolton(p, x, y, w, h):
    """A classified book: open pages with a red seal."""
    p.frame(x, y, x + w - 1, y + h - 1, INK)
    ix, iy = x + 2, y + 2
    iw, ih = w - 4, h - 4
    p.rect(ix, iy, ix + iw - 1, iy + ih - 1, (206, 210, 214))
    cx = ix + iw // 2
    top = iy + 18
    # open book: two white pages with ink outlines
    p.rect(ix + 34, top, cx - 2, top + 56, WHITE)
    p.frame(ix + 34, top, cx - 2, top + 56, INK, 1)
    p.rect(cx + 2, top, ix + iw - 34, top + 56, WHITE)
    p.frame(cx + 2, top, ix + iw - 34, top + 56, INK, 1)
    for ly in range(top + 10, top + 50, 9):
        p.hline(ix + 44, cx - 12, ly, GRAY, 1)
        p.hline(cx + 12, ix + iw - 44, ly, GRAY, 1)
    # red seal overlapping the fold
    p.disc(cx, top + 56, 14, RED)
    p.ring(cx, top + 56, 14, (120, 20, 16), 2)
    p.ring(cx, top + 56, 8, WHITE, 1)
    p.disc(cx, top + 56, 3, WHITE)
    # gavel below (kept above the frame's inner bottom edge)
    p.rect(cx - 34, top + 74, cx + 34, top + 80, (96, 64, 40))
    p.frame(cx - 34, top + 74, cx + 34, top + 80, INK, 1)
    p.rect(cx - 4, top + 66, cx + 4, top + 74, (70, 46, 28))


def pic_yoon(p, x, y, w, h):
    """Scales of justice on a deep blue ground."""
    p.frame(x, y, x + w - 1, y + h - 1, INK)
    ix, iy = x + 2, y + 2
    iw, ih = w - 4, h - 4
    p.rect(ix, iy, ix + iw - 1, iy + ih - 1, BLUE)
    for sx, sy in [(26, 12), (70, 22), (280, 10), (240, 24), (150, 8)]:
        p.disc(ix + sx, iy + sy, 1, WHITE)
    cx = ix + iw // 2
    top = iy + 12
    base = iy + ih - 12
    # pillar and base
    p.rect(cx - 3, top + 12, cx + 3, base - 8, GOLD)
    p.frame(cx - 3, top + 12, cx + 3, base - 8, INK, 1)
    p.rect(cx - 26, base - 8, cx + 26, base, GOLD)
    p.frame(cx - 26, base - 8, cx + 26, base, INK, 1)
    p.disc(cx, top + 8, 5, GOLD)
    p.ring(cx, top + 8, 5, INK, 1)
    # beam
    p.hline(cx - 78, cx + 78, top + 14, GOLD, 4)
    p.hline(cx - 78, cx + 78, top + 13, INK, 1)
    p.hline(cx - 78, cx + 78, top + 18, INK, 1)
    # two pans
    for px in (cx - 78, cx + 78):
        p.line(px, top + 18, px - 16, top + 46, GOLD, 2)
        p.line(px, top + 18, px + 16, top + 46, GOLD, 2)
        p.line(px - 16, top + 46, px + 16, top + 46, GOLD, 3)
        p.tri(px - 18, top + 46, px, top + 62, px + 18, top + 46, GOLD)
        p.line(px - 18, top + 46, px, top + 62, INK, 1)
        p.line(px + 18, top + 46, px, top + 62, INK, 1)


def pic_markets(p, x, y, w, h):
    """A falling market: red candles and a down line on a white board."""
    p.frame(x, y, x + w - 1, y + h - 1, INK)
    ix, iy = x + 2, y + 2
    iw, ih = w - 4, h - 4
    p.rect(ix, iy, ix + iw - 1, iy + ih - 1, WHITE)
    for gy in range(iy + 20, iy + ih - 8, 20):
        p.hline(ix, ix + iw - 1, gy, (228, 226, 220), 1)
    # candlesticks stepping down
    bars = [(26, 22, 14, 26), (66, 34, 12, 22), (106, 46, 14, 24),
            (146, 56, 12, 20), (186, 66, 14, 18)]
    for bx, by, bw, bh in bars:
        p.vline(ix + bx + bw // 2, iy + by - 6, iy + by + bh + 6, RED, 1)
        p.rect(ix + bx, iy + by, ix + bx + bw, iy + by + bh, RED)
    # trend line through the candle tops
    pts = [(ix + 26, iy + 18), (ix + 72, iy + 30), (ix + 112, iy + 42),
           (ix + 152, iy + 52), (ix + 192, iy + 62), (ix + 246, iy + 78)]
    for a, b in zip(pts, pts[1:]):
        p.line(a[0], a[1], b[0], b[1], RED, 3)
    for px, py in pts:
        p.disc(px, py, 3, RED)
        p.ring(px, py, 3, WHITE, 1)
    # down arrow at the end
    ax, ay = ix + 252, iy + 78
    p.line(ax, ay - 10, ax, ay + 12, RED, 4)
    p.tri(ax - 9, ay + 4, ax + 9, ay + 4, ax, ay + 18, RED)
    # small green up-tick crossed out, for contrast
    p.line(ix + 226, iy + 30, ix + 236, iy + 22, (60, 130, 70), 2)
    p.line(ix + 236, iy + 22, ix + 246, iy + 26, (60, 130, 70), 2)

# ------------------------------------------------------------------ layout
MARGIN = 24
RIGHT = W - MARGIN


def article(p, x, y, w, pic_h, kicker, head1, head2, body, draw_pic):
    """One story block: picture, kicker, two-line headline, wrapped body."""
    draw_pic(p, x, y, w, pic_h)
    ty = y + pic_h + 10
    p.text(kicker, x, ty, 2, RED)
    p.text(head1, x, ty + 24, 3, INK)
    p.text(head2, x, ty + 24 + 24, 3, INK)
    lines = wrap(body, (w + 2) // 12)
    by = ty + 24 + 24 + 28
    for ln in lines:
        p.text(ln, x, by, 2, INK)
        by += 17
    return by


def compose():
    p = Page()
    # masthead
    p.centred("WORLD IN ONE PAGE", W // 2, 26, 8, INK)
    p.centred("THE DAY'S WORLD NEWS IN A SINGLE IMAGE", W // 2, 90, 2, INK)
    date = "SATURDAY"
    rest = " 5 DECEMBER 2026"
    dw = text_width(date, 3) + text_width(rest, 3)
    dx = (W - dw) // 2
    p.text(date, dx, 114, 3, INK)
    p.text(rest, dx + text_width(date, 3), 114, 3, RED)
    p.hline(MARGIN, RIGHT, 140, INK, 2)
    # number strip
    nums = [("62", "KILLED IN PAPUA"), ("1", "MISSILE DOWNED"),
            ("23", "YOON YEARS"), ("50,761", "DOW AT CLOSE")]
    cell = 244
    for i, (num, lab) in enumerate(nums):
        cx = MARGIN + i * cell
        p.text(num, cx + 8, 152, 4, INK)
        p.text(lab, cx + 8, 182, 2, RED)
        if i:
            p.vline(cx, 148, 196, INK, 1)
    p.hline(MARGIN, RIGHT, 204, INK, 2)
    # lead story
    pic_papua(p, MARGIN, 212, 476, 276)
    tx = 516
    p.text("PAPUA - INDONESIA", tx, 218, 2, RED)
    p.text("RIOTS KILL 62", tx, 244, 5, INK)
    p.text("IN PAPUA", tx, 283, 5, INK)
    lead_body = ("Riots over Papua independence killed at least 62 people "
                 "since Dec 1, police said. A dorm attack in "
                 "Kendari and false reports of 18 dead students set off "
                 "the violence; 69 were hurt and 11,100 fled.")
    lines = wrap(lead_body, 40)
    by = 332
    for ln in lines:
        p.text(ln, tx, by, 2, INK)
        by += 17
    p.text("WAMENA 39 - INJURED 69 - 11,100 FLED", tx, 436, 2, RED)
    p.hline(MARGIN, RIGHT, 496, INK, 2)
    # middle row
    article(p, MARGIN, 504, 476, 88, "YEMEN - RIYADH",
            "MISSILE AT RIYADH", "SHOT DOWN",
            "The Saudi-led coalition said it downed a Houthi missile "
            "aimed at the Riyadh region in the early hours of Dec 5.",
            pic_riyadh)
    article(p, 524, 504, 476, 88, "UKRAINE - KYIV",
            "KYIV MOURNS", "ITS DEAD",
            "Kyiv mourned 13 killed in the Dec 2-3 strikes. The UN "
            "called the attacks among the most intense since 2022.",
            pic_kyiv)
    p.hline(MARGIN, RIGHT, 732, INK, 2)
    # bottom row
    article(p, MARGIN, 740, 317, 104, "WASHINGTON",
            "BOLTON GETS", "6 MONTHS",
            "Ex-security adviser John Bolton got six months for keeping "
            "classified material for a book.", pic_bolton)
    article(p, 353, 740, 317, 104, "SEOUL",
            "YOON GETS", "23 YEARS",
            "An appeals court cut ex-president Yoon's term to 23 years "
            "over a drone flight into North Korea.", pic_yoon)
    article(p, 682, 740, 317, 104, "NEW YORK - MARKETS",
            "STOCKS SINK", "AS AI SLIDES",
            "US stocks fell Friday as AI shares slid. The Dow lost 396; "
            "bitcoin fell below $50,000.", pic_markets)
    p.hline(MARGIN, RIGHT, 1000, INK, 2)
    p.centred("SOURCES: AFP, REUTERS, AP, CBS, YONHAP, CNBC, UN",
              W // 2, 1006, 1, GRAY)
    return p


# --------------------------------------------------------------------- png
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def write_png(p, path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += p.px[y * W * 3:(y + 1) * W * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    write_png(compose(), os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
