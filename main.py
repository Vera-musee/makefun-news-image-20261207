#!/usr/bin/env python3
"""make.fun news-image-20261207 entry.

Draws a 1024x1024 newspaper front page summing up the world news of
Monday 7 December 2026. Pure Python 3.13 standard library only: no Pillow,
no network, no randomness, no clock. Two runs write identical bytes.

The day's stories (researched 2026-12-08 from multiple news sources):
  1. ISRAEL  - Eisenkot forms a government; Knesset vote within a week
              could end Netanyahu's 19-year rule.
  2. HORMUZ  - Four oil tankers on fire after hitting mines in the Strait
              of Hormuz; a US F-16 was downed by friendly fire.
  3. RIYADH  - Houthi strike hits Riyadh's Faisaliah Tower and a power
              plant on Farasan Island.
  4. UKRAINE - Zelenskyy in London as the UK sends more Storm Shadow
              missiles; Kyiv hit, 2 killed; 24 wounded in Zaporizhzhia.
  5. SPACE   - China's Tianwen-2 collects an asteroid sample from
              Kamo'oalewa; NASA releases first images from the Roman
              Space Telescope.
  6. USA     - Trump threatens troop and aid cuts if the government shuts
              down; Senator Schumer will not seek re-election in 2028.
"""

import math
import os
import struct
import sys
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 231)
INK = (22, 21, 19)
RED = (179, 38, 30)
NAVY = (31, 58, 95)
GOLD = (201, 162, 39)
GREY = (68, 64, 58)
ORANGE = (217, 119, 6)
TEAL = (15, 118, 110)

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 bits, top row first, bit 4 = leftmost pixel.
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x0E, 0x10, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x04, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x01, 0x0E),
    " ": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    ",": (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    "-": (0x00, 0x00, 0x00, 0x0E, 0x00, 0x00, 0x00),
    ":": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ";": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    "+": (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
}
BLANK = (0x00,) * 7


def text_width(text, scale):
    return len(text) * 6 * scale


def wrap(text, scale, max_width):
    """Greedy word wrap; returns a list of lines fitting max_width px."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        r, g, b = c
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = r, g, b

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        half = t // 2
        while True:
            self.fill_rect(x0 - half, y0 - half, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_poly(self, pts, c):
        """Scanline fill of a simple polygon (even-odd rule)."""
        if not pts:
            return
        ys = [p[1] for p in pts]
        y0, y1 = max(0, min(ys)), min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x_a, y_a = pts[i]
                x_b, y_b = pts[(i + 1) % n]
                if (y_a <= y < y_b) or (y_b <= y < y_a):
                    x = x_a + (y - y_a) * (x_b - x_a) / (y_b - y_a)
                    xs.append(x)
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k]))
                xb = int(math.floor(xs[k + 1]))
                if xb >= xa:
                    self.hline(xa, y, xb - xa + 1, c)

    def circle(self, cx, cy, r, c, t=3):
        steps = max(72, r * 8)
        for i in range(steps):
            a = 2.0 * math.pi * i / steps
            x = int(round(cx + r * math.cos(a)))
            y = int(round(cy + r * math.sin(a)))
            self.fill_rect(x - t // 2, y - t // 2, t, t, c)

    def fill_circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.hline(cx - dx, cy + dy, 2 * dx + 1, c)

    def ellipse(self, cx, cy, rx, ry, c, t=3):
        steps = max(72, (rx + ry) * 4)
        for i in range(steps):
            a = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(a)))
            y = int(round(cy + ry * math.sin(a)))
            self.fill_rect(x - t // 2, y - t // 2, t, t, c)

    def glyph(self, x, y, ch, scale, c):
        rows = FONT.get(ch, BLANK)
        for row in range(7):
            bits = rows[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    self.fill_rect(x + col * scale, y + row * scale,
                                   scale, scale, c)

    def text(self, x, y, s, scale, c, align="left", box_w=None):
        if align != "left":
            w = text_width(s, scale)
            if align == "center":
                x = x + (box_w - w) // 2 if box_w is not None else x - w // 2
            elif align == "right":
                x = x - w if box_w is None else x + box_w - w
        cx = x
        for ch in s:
            self.glyph(cx, y, ch, scale, c)
            cx += 6 * scale
        return cx

    def para(self, x, y, s, scale, c, max_w, leading=None):
        """Wrapped paragraph; returns y just below the last line."""
        lh = leading if leading is not None else 7 * scale + 4
        for line in wrap(s, scale, max_w):
            self.text(x, y, line, scale, c)
            y += lh
        return y


# --------------------------------------------------------------- pictograms
def draw_globe(cv, cx, cy, r):
    cv.circle(cx, cy, r, NAVY, 4)
    cv.ellipse(cx, cy, int(r * 0.45), r, NAVY, 3)
    cv.ellipse(cx, cy, r, int(r * 0.42), NAVY, 3)
    cv.hline(cx - r, cy, 2 * r, NAVY, 3)
    cv.fill_circle(cx - int(r * 0.45), cy - int(r * 0.35), max(4, r // 7), NAVY)
    cv.fill_circle(cx + int(r * 0.5), cy + int(r * 0.3), max(4, r // 8), NAVY)
    cv.fill_circle(cx + int(r * 0.15), cy - int(r * 0.55), max(3, r // 10), NAVY)


def draw_ship_fire(cv, cx, cy, s):
    # hull (trapezoid), containers, mast, flames above
    hull = [(cx - 52 * s // 10, cy + 6 * s // 10),
            (cx + 52 * s // 10, cy + 6 * s // 10),
            (cx + 40 * s // 10, cy + 22 * s // 10),
            (cx - 40 * s // 10, cy + 22 * s // 10)]
    cv.fill_poly(hull, NAVY)
    cv.fill_rect(cx - 38 * s // 10, cy - 8 * s // 10, 20 * s // 10,
                 12 * s // 10, RED)
    cv.fill_rect(cx - 14 * s // 10, cy - 8 * s // 10, 20 * s // 10,
                 12 * s // 10, GOLD)
    cv.fill_rect(cx + 10 * s // 10, cy - 8 * s // 10, 20 * s // 10,
                 12 * s // 10, TEAL)
    cv.vline(cx + 34 * s // 10, cy - 26 * s // 10, 32 * s // 10, INK, 3)
    for dx, fh in ((-30, 26), (-8, 34), (16, 24)):
        fx = cx + dx * s // 10
        fy = cy - 10 * s // 10
        cv.fill_poly([(fx - 8 * s // 10, fy),
                      (fx, fy - fh * s // 10),
                      (fx + 8 * s // 10, fy)], ORANGE)
        cv.fill_poly([(fx - 4 * s // 10, fy),
                      (fx, fy - fh * s // 14),
                      (fx + 4 * s // 10, fy)], RED)
    cv.hline(cx - 58 * s // 10, cy + 26 * s // 10, 116 * s // 10, NAVY, 3)


def draw_tower(cv, cx, cy, s):
    # Faisaliah-style tower: tapered shaft, globe near the top, base
    shaft = [(cx - 7 * s // 10, cy - 30 * s // 10),
             (cx + 7 * s // 10, cy - 30 * s // 10),
             (cx + 16 * s // 10, cy + 26 * s // 10),
             (cx - 16 * s // 10, cy + 26 * s // 10)]
    cv.fill_poly(shaft, NAVY)
    cv.fill_circle(cx, cy - 38 * s // 10, 13 * s // 10, GOLD)
    cv.circle(cx, cy - 38 * s // 10, 13 * s // 10, INK, 2)
    cv.vline(cx, cy - 54 * s // 10, 6 * s // 10, INK, 3)
    cv.fill_rect(cx - 24 * s // 10, cy + 26 * s // 10, 48 * s // 10,
                 6 * s // 10, INK)
    for wy in range(-20, 22, 8):
        cv.fill_rect(cx - 2, cy + wy * s // 10, 4, 4, PAPER)


def draw_rocket(cv, cx, cy, s):
    # missile / rocket rising, with fins and flame
    cv.fill_poly([(cx, cy - 34 * s // 10),
                  (cx + 9 * s // 10, cy - 12 * s // 10),
                  (cx + 9 * s // 10, cy + 12 * s // 10),
                  (cx - 9 * s // 10, cy + 12 * s // 10),
                  (cx - 9 * s // 10, cy - 12 * s // 10)], RED)
    cv.fill_poly([(cx - 9 * s // 10, cy + 12 * s // 10),
                  (cx - 20 * s // 10, cy + 24 * s // 10),
                  (cx - 9 * s // 10, cy + 20 * s // 10)], INK)
    cv.fill_poly([(cx + 9 * s // 10, cy + 12 * s // 10),
                  (cx + 20 * s // 10, cy + 24 * s // 10),
                  (cx + 9 * s // 10, cy + 20 * s // 10)], INK)
    cv.fill_poly([(cx - 6 * s // 10, cy + 22 * s // 10),
                  (cx, cy + 40 * s // 10),
                  (cx + 6 * s // 10, cy + 22 * s // 10)], ORANGE)
    cv.fill_circle(cx, cy - 6 * s // 10, 4, PAPER)
    cv.line(cx - 34 * s // 10, cy - 30 * s // 10,
            cx - 22 * s // 10, cy - 18 * s // 10, NAVY, 3)
    cv.line(cx + 22 * s // 10, cy - 34 * s // 10,
            cx + 34 * s // 10, cy - 22 * s // 10, NAVY, 3)


def draw_planet(cv, cx, cy, r):
    cv.fill_circle(cx, cy, r, GOLD)
    cv.circle(cx, cy, r, INK, 3)
    cv.ellipse(cx, cy, int(r * 1.65), int(r * 0.42), NAVY, 4)
    cv.fill_circle(cx - int(r * 0.4), cy - int(r * 0.35), max(3, r // 8), NAVY)
    for dx, dy in ((-70, -52), (64, -58), (78, 44), (-78, 40)):
        cv.fill_rect(cx + dx, cy + dy, 4, 4, RED)


def draw_capitol(cv, cx, cy, s):
    # dome + colonnade + flag
    for dy in range(-26 * s // 10, 1):
        dx = int(math.sqrt(max(0, (26 * s // 10) ** 2 - dy * dy)))
        cv.hline(cx - dx, cy + dy, 2 * dx + 1, NAVY)
    cv.fill_rect(cx - 30 * s // 10, cy, 60 * s // 10, 8 * s // 10, NAVY)
    cv.fill_rect(cx - 36 * s // 10, cy + 8 * s // 10, 72 * s // 10,
                 22 * s // 10, NAVY)
    for i in range(-3, 4):
        col_x = cx + i * 10 * s // 10
        cv.vline(col_x - 2, cy + 10 * s // 10, 18 * s // 10, PAPER, 4)
    cv.vline(cx, cy - 44 * s // 10, 18 * s // 10, INK, 3)
    cv.fill_poly([(cx, cy - 44 * s // 10),
                  (cx + 16 * s // 10, cy - 40 * s // 10),
                  (cx, cy - 36 * s // 10)], RED)


# ------------------------------------------------------------------- layout
def build():
    cv = Canvas(W, H, PAPER)
    mx = 36          # margin
    rx = W - mx      # right edge

    # --- masthead
    cv.hline(mx, 28, rx - mx, INK, 4)
    cv.text(mx, 44, "THE WORLD", 8, INK)
    cv.text(rx, 62, "MONDAY 7 DECEMBER 2026", 3, INK, align="right")
    cv.hline(mx, 112, rx - mx, INK, 2)
    cv.text(mx, 122, "THE DAY IN ONE IMAGE", 2, RED)

    # --- lead story: Israel
    cv.text(mx, 152, "ISRAEL", 3, RED)
    cv.text(mx, 182, "EISENKOT FORMS", 5, INK)
    cv.text(mx, 224, "GOVERNMENT", 5, INK)
    cv.para(mx, 282, "KNESSET VOTE WITHIN A WEEK COULD END "
           "NETANYAHU'S 19-YEAR RULE", 2, GREY, 560)
    cv.para(mx, 348, "FORMER ARMY CHIEF UNITES THE OPPOSITION "
           "TO REPLACE THE PRIME MINISTER", 2, GREY, 560)
    draw_globe(cv, 812, 268, 92)
    cv.text(812, 372, "THE WORLD AT A GLANCE", 2, NAVY, align="center")

    cv.hline(mx, 412, rx - mx, INK, 2)

    # --- middle row: three panels
    panels = [
        (mx, "HORMUZ", "FOUR TANKERS BURN AFTER MINE STRIKES",
         "US JET DOWNED BY FRIENDLY FIRE NEAR HORMUZ", "ship"),
        (360, "RIYADH", "HOUTHI STRIKE HITS RIYADH TOWER",
         "FAISALIAH TOWER AND POWER PLANT HIT", "tower"),
        (684, "UKRAINE", "ZELENSKYY IN LONDON AS UK SENDS MISSILES",
         "KYIV HIT, 2 KILLED; 24 WOUNDED IN ZAPORIZHZHIA", "rocket"),
    ]
    for px, kick, head, sub, kind in panels:
        cx = px + 152
        if kind == "ship":
            draw_ship_fire(cv, cx, 500, 10)
        elif kind == "tower":
            draw_tower(cv, cx, 500, 10)
        else:
            draw_rocket(cv, cx, 500, 10)
        cv.text(px, 576, kick, 2, RED)
        cv.para(px, 600, head, 3, INK, 304, leading=25)
        y = 600 + 25 * len(wrap(head, 3, 304))
        cv.para(px, y + 8, sub, 2, GREY, 304, leading=18)
    cv.vline(350, 432, 268, INK, 2)
    cv.vline(674, 432, 268, INK, 2)

    cv.hline(mx, 716, rx - mx, INK, 2)

    # --- bottom row: two panels
    draw_planet(cv, 110, 836, 52)
    cv.text(196, 756, "SPACE", 2, RED)
    y = cv.para(196, 780, "CHINA'S TIANWEN-2 GRABS ASTEROID SAMPLE",
                3, INK, 300, leading=25)
    cv.para(196, y + 8, "NASA'S ROMAN TELESCOPE SENDS FIRST IMAGES",
            2, GREY, 300, leading=18)

    draw_capitol(cv, 612, 836, 10)
    cv.text(700, 756, "USA", 2, RED)
    y = cv.para(700, 780, "TRUMP THREATENS AID CUTS IN SHUTDOWN FIGHT",
                3, INK, 288, leading=25)
    cv.para(700, y + 8, "SCHUMER WILL NOT SEEK RE-ELECTION IN 2028",
            2, GREY, 288, leading=18)
    cv.vline(512, 736, 224, INK, 2)

    # --- footer
    cv.hline(mx, 976, rx - mx, INK, 2)
    cv.text(512, 988, "7 DECEMBER 2026 - SIX STORIES THAT DEFINED "
            "THE DAY", 2, INK, align="center")
    return cv


# ---------------------------------------------------------------------- PNG
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    cv = build()
    path = os.path.join(outdir, "entry.png")
    size = write_png(cv, path)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, W, H),
          file=sys.stderr)
    if size > 1048576:
        print("WARNING: entry.png exceeds the 1 MiB gate", file=sys.stderr)


if __name__ == "__main__":
    main()
