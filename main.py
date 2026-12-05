#!/usr/bin/env python3
"""news-image-20261205: sum up the world news of Saturday 5 December 2026
in one 1024x1024 image.

Pure Python standard library only. No network, no randomness, no clock:
running it twice writes the exact same bytes to /output/entry.png.

Design: a newspaper front page. One lead story (the F-16 down near the
Strait of Hormuz), three big-number stories, four briefs, and a ticker of
smaller items. Every headline is drawn with a built-in 5x7 bitmap font so
the program needs no font files at all.
"""

import binascii
import math
import os
import struct
import sys
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
BG      = (12, 20, 36)    # deep navy page
PANEL   = (19, 31, 56)    # panel fill
PANEL2  = (23, 38, 68)    # lighter panel (lead art side)
BORDER  = (44, 62, 94)    # thin panel border
INK     = (244, 247, 251)  # near-white text
MUTED   = (147, 163, 190)  # grey-blue secondary text
GOLD    = (232, 184, 75)   # header accent
RED     = (229, 72, 77)    # breaking / lead accent
ORANGE  = (232, 130, 58)   # fire
AMBER   = (232, 184, 75)   # hostages
VIOLET  = (155, 126, 222)  # Russia
BLUE    = (91, 141, 239)   # Ukraine
SLATE   = (140, 160, 190)  # justice
TEAL    = (63, 182, 178)   # markets
RUST    = (217, 108, 79)   # Papua
SEA     = (36, 90, 140)    # sea in the lead art
SKY     = (28, 48, 84)    # sky in the lead art

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph is 7 rows of 5 bits. '#' = ink, '.' = empty. Uppercase only;
# text is upper-cased before drawing.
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
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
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
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '<': ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
    '>': ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '•': ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
}

# Blank glyph for anything not in the table.
BLANK = ("00000", "00000", "00000", "00000", "00000", "00000", "00000")


def text_width(text, scale):
    """Pixel width of text at the given scale (6 px advance per glyph)."""
    return len(text) * 6 * scale


def text_height(scale):
    return 7 * scale


class Canvas:
    """An RGB framebuffer with small drawing helpers."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i] = color[0]
            self.buf[i + 1] = color[1]
            self.buf[i + 2] = color[2]

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def rect(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def hline(self, x, y, w, color, t=1):
        self.fill_rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.fill_rect(x, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        """Bresenham line with a square brush of size t."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        half = t // 2
        while True:
            self.fill_rect(x0 - half, y0 - half, t, t, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def filled_circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            span = int((r * r - (yy - cy) * (yy - cy)) ** 0.5)
            self.fill_rect(cx - span, yy, span * 2 + 1, 1, color)

    def polygon(self, points, color):
        """Scanline fill of a simple polygon (list of (x, y))."""
        if len(points) < 3:
            return
        ys = [p[1] for p in points]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                    xs.append(x)
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[j]), y,
                               max(1, int(xs[j + 1]) - int(xs[j])), 1, color)

    # ------------------------------------------------------------ text
    def draw_glyph(self, x, y, ch, scale, color):
        glyph = FONT.get(ch, BLANK)
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '1':
                    self.fill_rect(x + col * scale, y + row * scale,
                                   scale, scale, color)

    def draw_text(self, x, y, text, scale, color):
        """Draw one line; returns the width in pixels."""
        text = text.upper()
        cx = x
        for ch in text:
            self.draw_glyph(cx, y, ch, scale, color)
            cx += 6 * scale
        return cx - x

    def draw_text_centered(self, cx, y, text, scale, color):
        w = text_width(text.upper(), scale)
        return self.draw_text(cx - w // 2, y, text, scale, color)

    def wrap_lines(self, text, max_w, scale):
        """Greedy word wrap; returns a list of lines that fit max_w."""
        words = text.upper().split(' ')
        lines = []
        cur = ''
        for word in words:
            trial = word if not cur else cur + ' ' + word
            if text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def draw_wrapped(self, x, y, text, max_w, scale, color, leading=None):
        """Draw wrapped text; returns the y just below the last line."""
        if leading is None:
            leading = 7 * scale + 6
        for line in self.wrap_lines(text, max_w, scale):
            self.draw_text(x, y, line, scale, color)
            y += leading
        return y


# ------------------------------------------------------------------- PNG
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(cv):
    """Encode the canvas as a deterministic PNG byte string."""
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        i = y * cv.w * 3
        raw += cv.buf[i:i + cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += _chunk(b"IEND", b"")
    return png


# -------------------------------------------------------------- art bits
def draw_jet(cv, x, y, s, color):
    """A small side-view jet silhouette, drawn from a point list."""
    pts = [(0, 12), (26, 5), (62, 0), (74, 3), (58, 8), (86, 10),
           (86, 14), (58, 13), (66, 21), (58, 23), (30, 17), (8, 19),
           (0, 15)]
    cv.polygon([(x + px * s, y + py * s) for px, py in pts], color)
    # cockpit window
    cv.polygon([(x + 52 * s, y + 5 * s), (x + 62 * s, y + 2 * s),
                (x + 66 * s, y + 5 * s), (x + 54 * s, y + 7 * s)], BG)


def draw_flame(cv, x, y, s, color):
    pts = [(6, 0), (10, 8), (16, 4), (20, 14), (24, 10), (22, 24),
           (14, 30), (4, 26), (0, 16), (4, 12)]
    cv.polygon([(x + px * s, y + py * s) for px, py in pts], color)
    cv.polygon([(x + 10 * s, y + 14 * s), (x + 14 * s, y + 20 * s),
                (x + 10 * s, y + 26 * s), (x + 7 * s, y + 20 * s)],
               (255, 220, 120))


def draw_bars(cv, x, y, w, h, color):
    """Prison bars: vertical slats with top and bottom rails."""
    cv.fill_rect(x, y, w, 4, color)
    cv.fill_rect(x, y + h - 4, w, 4, color)
    for i in range(4):
        bx = x + 4 + i * ((w - 8) // 3)
        cv.fill_rect(bx, y, 4, h, color)


def draw_burst(cv, cx, cy, r, color):
    """An 8-point starburst for an explosion."""
    pts = []
    for i in range(16):
        ang = 3.14159265 * i / 8.0
        rr = r if i % 2 == 0 else r // 2
        pts.append((int(cx + rr * math.cos(ang)),
                    int(cy + rr * math.sin(ang))))
    cv.polygon(pts, color)


# ---------------------------------------------------------------- layout
def draw_header(cv):
    cv.draw_text(28, 26, "SATURDAY - 5 DECEMBER 2026", 3, GOLD)
    cv.draw_text(28, 58, "THE WORLD IN ONE IMAGE", 5, INK)
    cv.draw_text(28, 96, "THE DAY'S BIGGEST STORIES, DRAWN AS ONE FRONT PAGE",
                 2, MUTED)
    cv.hline(28, 116, W - 56, GOLD, 3)


def draw_lead(cv):
    x, y, w, h = 28, 132, W - 56, 316
    cv.fill_rect(x, y, w, h, PANEL)
    cv.rect(x, y, w, h, BORDER)
    # red LEAD chip
    cv.fill_rect(52, 152, 150, 30, RED)
    cv.draw_text(52 + (150 - text_width("LEAD STORY", 2)) // 2, 158,
                 "LEAD STORY", 2, INK)
    # headline, two lines
    cv.draw_text(52, 200, "F-16 DOWN NEAR", 4, INK)
    cv.draw_text(52, 236, "STRAIT OF HORMUZ", 4, INK)
    # deck
    cv.draw_wrapped(52, 292,
                    "U.S. fighter jet crashes; pilot safe. Trump confirms. "
                    "Iran claims a second shootdown - unverified.",
                    568, 3, MUTED)
    cv.draw_text(52, 412, "PILOT SAFE  •  GULF OF OMAN", 2, GOLD)
    # art side: sky, jet, waves
    ax, ay, aw, ah = 660, 152, 312, 276
    cv.fill_rect(ax, ay, aw, ah, SKY)
    cv.rect(ax, ay, aw, ah, BORDER)
    draw_jet(cv, ax + 28, ay + 62, 3, INK)
    for k in range(3):
        wy = ay + ah - 78 + k * 22
        prev = None
        for xx in range(ax + 14, ax + aw - 14, 8):
            yy = wy + int(5 * math.sin((xx - ax) / 34.0 + k))
            if prev is not None:
                cv.line(prev[0], prev[1], xx, yy, SEA, 3)
            prev = (xx, yy)
    cv.draw_text_centered(ax + aw // 2, ay + ah - 30,
                          "STRAIT OF HORMUZ", 2, MUTED)


def big_panel(cv, x, y, w, h, kicker, accent, number, unit, desc, icon):
    cv.fill_rect(x, y, w, h, PANEL)
    cv.rect(x, y, w, h, BORDER)
    cv.draw_text(x + 20, y + 18, kicker, 2, accent)
    if icon == "flame":
        draw_flame(cv, x + w - 52, y + 16, 1, ORANGE)
    elif icon == "bars":
        draw_bars(cv, x + w - 62, y + 16, 44, 30, AMBER)
    elif icon == "burst":
        draw_burst(cv, x + w - 34, y + 34, 20, VIOLET)
    ny = y + 52
    cv.draw_text(x + 20, ny, number, 7, INK)
    ux = x + 20 + text_width(number, 7) + 14
    cv.draw_text(ux, ny + 22, unit, 3, accent)
    cv.draw_wrapped(x + 20, ny + 66, desc, w - 40, 2, MUTED)


def small_panel(cv, x, y, w, h, kicker, accent, headline, desc):
    cv.fill_rect(x, y, w, h, PANEL)
    cv.rect(x, y, w, h, BORDER)
    cv.fill_rect(x, y, w, 6, accent)
    cv.draw_text(x + 16, y + 20, kicker, 2, accent)
    yy = cv.draw_wrapped(x + 16, y + 48, headline, w - 32, 3, INK)
    cv.draw_wrapped(x + 16, yy + 10, desc, w - 32, 2, MUTED)


def draw_page(cv):
    draw_header(cv)
    draw_lead(cv)
    # row 2: three big-number stories
    y2, h2 = 464, 216
    big_panel(cv, 28, y2, 312, h2, "CHINA", ORANGE, "26", "DEAD",
              "Truck blaze in a Fujian tunnel.", "flame")
    big_panel(cv, 356, y2, 312, h2, "PAKISTAN", AMBER, "30", "HOSTAGES",
              "Baloch separatists seize mine workers at Reko Diq.",
              "bars")
    big_panel(cv, 684, y2, 312, h2, "RUSSIA", VIOLET, "5", "DEAD",
              "Blast at a nuclear centre; sites grow near Finland.",
              "burst")
    # row 3: four briefs
    y3, h3 = 696, 208
    small_panel(cv, 28, y3, 230, h3, "UKRAINE", BLUE, "KYIV HIT",
                "2 dead; Abu Dhabi talks end in stalemate.")
    small_panel(cv, 274, y3, 230, h3, "U.S. JUSTICE", SLATE, "BOLTON",
                "Jailed 6 months over classified papers.")
    small_panel(cv, 520, y3, 230, h3, "MARKETS", TEAL, "BTC <$43K",
                "Down 16% in a day; stocks fall.")
    small_panel(cv, 766, y3, 230, h3, "PAPUA", RUST, "TOLL 62",
                "Deaths climb after unrest.")
    # ticker: smaller items, three short lines (each must fit 968 px)
    cv.draw_text(28, 912,
                 "ALSO: NVIDIA DELAYS EARNINGS  •  23 MIGRANTS DROWN OFF "
                 "TUNISIA",
                 2, MUTED)
    cv.draw_text(28, 932,
                 "GAZA FORCE DUE IN 30-60 DAYS  •  CHINA TESTS SATELLITE "
                 "WEAPON",
                 2, MUTED)
    cv.draw_text(28, 952,
                 "FORT HOOD SHOOTER EXECUTION SET FOR TODAY",
                 2, MUTED)
    # footer
    cv.hline(28, 972, W - 56, BORDER, 1)
    cv.draw_text_centered(W // 2, 984,
                          "ILLUSTRATED SUMMARY OF 5 DECEMBER 2026",
                          2, MUTED)


def main():
    out = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")
    cv = Canvas(W, H, BG)
    draw_page(cv)
    data = encode_png(cv)
    d = os.path.dirname(out)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(out, "wb") as f:
        f.write(data)
    print("WROTE %s %d bytes" % (out, len(data)))


if __name__ == "__main__":
    main()
