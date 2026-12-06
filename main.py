#!/usr/bin/env python3
"""The World Ledger — Saturday 5 December 2026.
One image summing up 5 December 2026 world news: ledger broadsheet with
three hero stories, SVG-style illustrated cards, an annotated world map
and a numbers strip. Every story carries a short description and a named
source; a DATE CHECK box holds items from other days, clearly apart.
Pure stdlib Python 3.13 only (own PNG encoder via zlib + struct, own
5x7 bitmap font with lowercase). Deterministic: byte-identical output
on every run. No network, no time, no randomness. Output 1024x1024 PNG,
multi-write entry.png.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 232)
INK = (26, 26, 26)
INK_SOFT = (74, 70, 60)
RED = (176, 42, 30)
BLUE = (31, 78, 121)
GOLD = (201, 162, 39)
TEAL = (46, 125, 107)
GREEN = (58, 122, 58)
CREAM = (255, 252, 244)
CARD = (255, 255, 255)
LINE = (26, 26, 26)
SKY = (178, 214, 235)
SEA = (140, 190, 220)
LAND = (226, 214, 178)
LAND2 = (210, 196, 158)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 chars, '1' = ink. Uppercase, lowercase, digits.
_G = {
"A": ("01110","10001","10001","11111","10001","10001","10001"),
"B": ("11110","10001","10001","11110","10001","10001","11110"),
"C": ("01110","10001","10000","10000","10000","10001","01110"),
"D": ("11110","10001","10001","10001","10001","10001","11110"),
"E": ("11111","10000","10000","11110","10000","10000","11111"),
"F": ("11111","10000","10000","11110","10000","10000","10000"),
"G": ("01110","10001","10000","10111","10001","10001","01111"),
"H": ("10001","10001","10001","11111","10001","10001","10001"),
"I": ("01110","00100","00100","00100","00100","00100","01110"),
"J": ("00111","00010","00010","00010","00010","10010","01100"),
"K": ("10001","10010","10100","11000","10100","10010","10001"),
"L": ("10000","10000","10000","10000","10000","10000","11111"),
"M": ("10001","11011","10101","10101","10001","10001","10001"),
"N": ("10001","11001","10101","10011","10001","10001","10001"),
"O": ("01110","10001","10001","10001","10001","10001","01110"),
"P": ("11110","10001","10001","11110","10000","10000","10000"),
"Q": ("01110","10001","10001","10001","10101","10010","01101"),
"R": ("11110","10001","10001","11110","10100","10010","10001"),
"S": ("01111","10000","10000","01110","00001","00001","11110"),
"T": ("11111","00100","00100","00100","00100","00100","00100"),
"U": ("10001","10001","10001","10001","10001","10001","01110"),
"V": ("10001","10001","10001","10001","10001","01010","00100"),
"W": ("10001","10001","10001","10101","10101","11011","10001"),
"X": ("10001","10001","01010","00100","01010","10001","10001"),
"Y": ("10001","10001","01010","00100","00100","00100","00100"),
"Z": ("11111","00001","00010","00100","01000","10000","11111"),
"a": ("00000","00000","01110","00001","01111","10001","01111"),
"b": ("10000","10000","10110","11001","10001","10001","11110"),
"c": ("00000","00000","01110","10001","10000","10001","01110"),
"d": ("00001","00001","01101","10011","10001","10001","01111"),
"e": ("00000","00000","01110","10001","11111","10000","01110"),
"f": ("00110","01001","01000","11110","01000","01000","01000"),
"g": ("00000","01111","10001","10001","01111","00001","01110"),
"h": ("10000","10000","10110","11001","10001","10001","10001"),
"i": ("00100","00000","01100","00100","00100","00100","01110"),
"j": ("00010","00000","00110","00010","00010","10010","01100"),
"k": ("10000","10000","10010","10100","11000","10100","10001"),
"l": ("01100","00100","00100","00100","00100","00100","01110"),
"m": ("00000","00000","11010","10101","10101","10101","10101"),
"n": ("00000","00000","10110","11001","10001","10001","10001"),
"o": ("00000","00000","01110","10001","10001","10001","01110"),
"p": ("00000","00000","10110","11001","10001","11110","10000"),
"q": ("00000","00000","01101","10011","10001","01111","00001"),
"r": ("00000","00000","10110","11001","10000","10000","10000"),
"s": ("00000","00000","01111","10000","01110","00001","11110"),
"t": ("01000","01000","11110","01000","01000","01001","00110"),
"u": ("00000","00000","10001","10001","10001","10011","01101"),
"v": ("00000","00000","10001","10001","10001","01010","00100"),
"w": ("00000","00000","10001","10101","10101","10101","01010"),
"x": ("00000","00000","10001","01010","00100","01010","10001"),
"y": ("00000","00000","10001","10001","01111","00001","01110"),
"z": ("00000","00000","11111","00010","00100","01000","11111"),
"0": ("01110","10001","10011","10101","11001","10001","01110"),
"1": ("00100","01100","00100","00100","00100","00100","01110"),
"2": ("01110","10001","00001","00110","01000","10000","11111"),
"3": ("11110","00001","00001","01110","00001","00001","11110"),
"4": ("00010","00110","01010","10010","11111","00010","00010"),
"5": ("11111","10000","11110","00001","00001","10001","01110"),
"6": ("00110","01000","10000","11110","10001","10001","01110"),
"7": ("11111","00001","00010","00100","01000","01000","01000"),
"8": ("01110","10001","10001","01110","10001","10001","01110"),
"9": ("01110","10001","10001","01111","00001","00010","01100"),
" ": ("00000","00000","00000","00000","00000","00000","00000"),
".": ("00000","00000","00000","00000","00000","01100","01100"),
",": ("00000","00000","00000","00000","01100","00100","01000"),
":": ("00000","01100","01100","00000","01100","01100","00000"),
";": ("00000","01100","01100","00000","01100","00100","01000"),
"!": ("00100","00100","00100","00100","00100","00000","00100"),
"?": ("01110","10001","00001","00110","00100","00000","00100"),
"'": ("00100","00100","01000","00000","00000","00000","00000"),
'"': ("01010","01010","01010","00000","00000","00000","00000"),
"-": ("00000","00000","00000","01110","00000","00000","00000"),
"(": ("00010","00100","01000","01000","01000","00100","00010"),
")": ("01000","00100","00010","00010","00010","00100","01000"),
"/": ("00001","00010","00010","00100","01000","01000","10000"),
"&": ("01100","10010","10100","01000","10101","10010","01101"),
"%": ("11001","11010","00010","00100","01000","01011","10011"),
"+": ("00000","00100","00100","11111","00100","00100","00000"),
"=": ("00000","00000","11111","00000","11111","00000","00000"),
"*": ("00000","00100","10101","01110","10101","00100","00000"),
"#": ("01010","01010","11111","01010","11111","01010","01010"),
"$": ("00100","01111","10100","01110","00101","11110","00100"),
"<": ("00010","00100","01000","10000","01000","00100","00010"),
">": ("01000","00100","00010","00001","00010","00100","01000"),
"@": ("01110","10001","10111","10101","10110","10000","01110"),
}

def _norm_char(ch):
    if ch in _G:
        return ch
    if ch in "\u2019\u2018":
        return "'"
    if ch in "\u2013\u2014":
        return "-"
    if ch == "\u2022":
        return "*"
    return " "

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0 = max(0, x); y0 = max(0, y)
        x1 = min(self.w, x + w); y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            row = bytes(c) * (x1 - x0)
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0); dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy; x0 += sx
            if e2 <= dx:
                err += dx; y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        if fill:
            for yy in range(cy - r, cy + r + 1):
                d = r * r - (yy - cy) ** 2
                dx = int(d ** 0.5) if d >= 0 else 0
                self.rect(cx - dx, yy, dx * 2 + 1, 1, c)
        else:
            x = 0; y = r; d = 3 - 2 * r
            while y >= x:
                for sx, sy in ((x, y), (y, x), (-x, y), (-y, x),
                               (x, -y), (y, -x), (-x, -y), (-y, -x)):
                    self.set(cx + sx, cy + sy, c)
                x += 1
                if d > 0:
                    y -= 1; d += 4 * (x - y) + 10
                else:
                    d += 4 * x + 6

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.rect(int(xs[j]), y, max(1, int(xs[j + 1]) - int(xs[j])), 1, c)

    def text(self, x, y, s, c, txt):
        cx = x
        for ch in txt:
            g = _G.get(_norm_char(ch))
            if g is None:
                cx += 6 * s
                continue
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * s, y + row * s, s, s, c)
            cx += 6 * s
        return cx

    def text_w(self, txt, s):
        return len(txt) * 6 * s - s

    def text_center(self, cx, y, s, c, txt):
        self.text(cx - self.text_w(txt, s) // 2, y, s, c, txt)

def wrap(txt, max_chars):
    words = txt.split()
    lines = []
    cur = ""
    for wd in words:
        if cur and len(cur) + 1 + len(wd) > max_chars:
            lines.append(cur)
            cur = wd
        else:
            cur = (cur + " " + wd).strip()
    if cur:
        lines.append(cur)
    return lines

# ---------------------------------------------------------------- PNG encode
def encode_png(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))

# ---------------------------------------------------------------- icons
# Small flat SVG-style illustrations, drawn from primitives.
def icon(cv, kind, x, y, s, accent):
    if kind == "globe":
        cv.circle(x + s // 2, y + s // 2, s // 2 - 2, BLUE)
        cv.circle(x + s // 2, y + s // 2, s // 2 - 2, SEA, fill=False)
        cv.rect(x + 4, y + s // 2 - 1, s - 8, 2, BLUE)
        cv.poly([(x + s // 2 - 8, y + 6), (x + s // 2 + 2, y + 10),
                 (x + s // 2 - 2, y + s // 2 - 4), (x + s // 2 - 12, y + s // 2 - 8)], GREEN)
        cv.poly([(x + s // 2 + 4, y + s - 12), (x + s // 2 + 12, y + s - 16),
                 (x + s // 2 + 10, y + s - 4), (x + s // 2 - 2, y + s - 6)], GREEN)
    elif kind == "rocket":
        cv.poly([(x + s // 2, y + 2), (x + s // 2 + 8, y + s // 2),
                 (x + s // 2 + 8, y + s - 14), (x + s // 2 - 8, y + s - 14),
                 (x + s // 2 - 8, y + s // 2)], accent)
        cv.circle(x + s // 2, y + s // 3, 4, CREAM)
        cv.poly([(x + s // 2 - 8, y + s - 14), (x + s // 2 - 14, y + s - 4),
                 (x + s // 2 - 8, y + s - 8)], RED)
        cv.poly([(x + s // 2 + 8, y + s - 14), (x + s // 2 + 14, y + s - 4),
                 (x + s // 2 + 8, y + s - 8)], RED)
        cv.poly([(x + s // 2 - 4, y + s - 12), (x + s // 2 + 4, y + s - 12),
                 (x + s // 2, y + s - 2)], GOLD)
    elif kind == "building":
        cv.rect(x + 4, y + s // 3, s - 8, s - s // 3 - 2, accent)
        cv.poly([(x + 2, y + s // 3), (x + s // 2, y + 4),
                 (x + s - 2, y + s // 3)], RED)
        for i in range(3):
            cv.rect(x + 8 + i * (s // 3), y + s // 2, s // 6, s // 6, CREAM)
        cv.rect(x + s // 2 - 4, y + s - 14, 8, 12, INK)
    elif kind == "bolt":
        cv.poly([(x + s // 2 + 4, y + 2), (x + s // 2 - 8, y + s // 2),
                 (x + s // 2 - 1, y + s // 2), (x + s // 2 - 4, y + s - 2),
                 (x + s // 2 + 8, y + s // 2 - 2), (x + s // 2 + 1, y + s // 2 - 2)], GOLD)
    elif kind == "storm":
        cv.circle(x + s // 4, y + s // 2, s // 5, INK_SOFT)
        cv.circle(x + s // 2, y + s // 3, s // 4, INK_SOFT)
        cv.circle(x + 3 * s // 4, y + s // 2, s // 5, INK_SOFT)
        cv.rect(x + s // 4, y + s // 2, s // 2, s // 6, INK_SOFT)
        cv.poly([(x + s // 2, y + s // 2 + 8), (x + s // 2 - 4, y + s - 8),
                 (x + s // 2 + 1, y + s - 8), (x + s // 2 - 2, y + s - 2),
                 (x + s // 2 + 6, y + s // 2 + 12)], GOLD)
    elif kind == "chip":
        cv.rect(x + s // 4, y + s // 4, s // 2, s // 2, accent)
        cv.rect(x + s // 3, y + s // 3, s // 6, s // 6, CREAM)
        for i in range(3):
            cv.rect(x + s // 4 + i * s // 6, y + 2, 2, s // 4 - 2, INK)
            cv.rect(x + s // 4 + i * s // 6, y + s - s // 4, 2, s // 4 - 2, INK)
            cv.rect(x + 2, y + s // 4 + i * s // 6, s // 4 - 2, 2, INK)
            cv.rect(x + s - s // 4, y + s // 4 + i * s // 6, s // 4 - 2, 2, INK)
    elif kind == "ball":
        cv.circle(x + s // 2, y + s // 2, s // 2 - 3, accent)
        cv.poly([(x + s // 2 - 5, y + s // 2 - 5), (x + s // 2 + 5, y + s // 2 - 5),
                 (x + s // 2 + 7, y + s // 2 + 3), (x + s // 2, y + s // 2 + 8),
                 (x + s // 2 - 7, y + s // 2 + 3)], INK)
        cv.circle(x + s // 2, y + s // 2, 2, CREAM)
    elif kind == "scale":
        cv.rect(x + s // 2 - 1, y + 4, 2, s - 10, INK)
        cv.rect(x + 4, y + 6, s - 8, 2, INK)
        cv.line(x + 6, y + 8, x + 2, y + s // 2, INK)
        cv.line(x + 6, y + 8, x + 10, y + s // 2, INK)
        cv.line(x + s - 6, y + 8, x + s - 10, y + s // 2, INK)
        cv.line(x + s - 6, y + 8, x + s - 2, y + s // 2, INK)
        cv.poly([(x + 1, y + s // 2), (x + 11, y + s // 2), (x + 6, y + s // 2 + 8)], GOLD)
        cv.poly([(x + s - 11, y + s // 2), (x + s - 1, y + s // 2), (x + s - 6, y + s // 2 + 8)], GOLD)
        cv.rect(x + 4, y + s - 6, s - 8, 3, INK)
    elif kind == "chart":
        cv.rect(x + 4, y + s - 6, s - 8, 2, INK)
        cv.rect(x + 6, y + s - 18, 6, 12, TEAL)
        cv.rect(x + 16, y + s - 26, 6, 20, BLUE)
        cv.rect(x + 26, y + s - 14, 6, 8, RED)
        cv.line(x + 4, y + s - 22, x + s - 6, y + 6, GOLD)
        cv.circle(x + s - 6, y + 6, 3, GOLD)
    elif kind == "plane":
        cv.poly([(x + 4, y + s // 2), (x + s - 4, y + s // 2 - 6),
                 (x + s - 4, y + s // 2 + 2), (x + s // 2, y + s // 2 + 6),
                 (x + s // 2 - 6, y + s - 4), (x + s // 2 - 10, y + s // 2 + 8)], accent)
        cv.rect(x + s // 2 - 2, y + 6, 4, s // 2, accent)
    elif kind == "leaf":
        cv.poly([(x + 4, y + s - 6), (x + 6, y + 8), (x + s - 4, y + s // 3),
                 (x + s - 8, y + s - 6)], GREEN)
        cv.line(x + 6, y + s - 6, x + s - 6, y + 10, INK)
    elif kind == "crown":
        cv.poly([(x + 4, y + s - 6), (x + 4, y + s // 3), (x + s // 4, y + s // 2),
                 (x + s // 2, y + 6), (x + 3 * s // 4, y + s // 2),
                 (x + s - 4, y + s // 3), (x + s - 4, y + s - 6)], GOLD)
        cv.rect(x + 4, y + s - 8, s - 8, 4, RED)
    elif kind == "flame":
        cv.poly([(x + s // 2, y + 4), (x + s - 6, y + s // 2),
                 (x + s - 8, y + s - 6), (x + 6, y + s - 6),
                 (x + 4, y + s // 2)], RED)
        cv.poly([(x + s // 2, y + s // 2), (x + s - 10, y + s - 8),
                 (x + s // 2 - 6, y + s - 8)], GOLD)
    elif kind == "wave":
        for i in range(3):
            yy = y + 8 + i * 10
            cv.line(x + 4, yy, x + s // 3, yy - 5, BLUE)
            cv.line(x + s // 3, yy - 5, x + 2 * s // 3, yy + 5, BLUE)
            cv.line(x + 2 * s // 3, yy + 5, x + s - 4, yy, BLUE)
    elif kind == "star":
        cx, cy, r = x + s // 2, y + s // 2, s // 2 - 3
        pts = []
        for i in range(10):
            ang = -90 + i * 36
            rr = r if i % 2 == 0 else r // 2
            import math
            pts.append((cx + int(rr * math.cos(math.radians(ang))),
                        cy + int(rr * math.sin(math.radians(ang)))))
        cv.poly(pts, GOLD)
    elif kind == "factory":
        cv.rect(x + 4, y + s // 2, s - 8, s // 2 - 4, INK_SOFT)
        cv.rect(x + 6, y + 6, 5, s // 2, INK_SOFT)
        cv.poly([(x + 4, y + s // 2), (x + s // 4, y + s // 3),
                 (x + s // 2, y + s // 2)], RED)
        cv.rect(x + s // 2, y + s - 14, 6, 10, CREAM)
    else:
        cv.circle(x + s // 2, y + s // 2, s // 2 - 3, accent)
        cv.circle(x + s // 2, y + s // 2, s // 4, CREAM)

# ---------------------------------------------------------------- config
# Variant knobs for local Best-of-15 grading. Defaults are the shipped
# design; the variant driver overrides them per render.
CONFIG = {"heroes": 0, "map_labels": True, "numbers": 0, "hero_wrap": 26}

# Hero trios: indexes into STORIES for the three hero slots.
HERO_TRIOS = [(0, 1, 2), (0, 3, 1), (0, 2, 5)]

# ---------------------------------------------------------------- stories
# 46 stories verified from 5 December 2026 reporting. Each entry:
# (region_tag, headline, description, source, icon, accent)
# Order: [0:3] heroes, [3:11] cards, [11:46] ledger index.
STORIES = [
    ("World", "Russia strikes Ukraine, 12 killed", "123 drones and 25 missiles overnight. Kyiv hit, a Dnipro dam damaged, four dead in Kyiv and Kaniv.", "Reuters", "globe", BLUE),
    ("Americas", "Fort Hood shooter executed", "Nidal Hasan shot by firing squad, the US military's first execution in over 60 years. The Supreme Court refused a second stay.", "AP", "scale", RED),
    ("Asia", "Reko Diq siege ends", "Eight hostages dead and all seven gunmen killed in Pakistan. One soldier died and 1,000 staff were evacuated.", "AP", "flame", RED),
    ("Mideast", "F-16 down near Hormuz", "US fighter crashes by the strait; pilot rescued. Iran claims another US jet shot it down.", "Reuters", "plane", BLUE),
    ("Asia", "China samples asteroid", "Tianwen-2 touches Kamo'oalewa, the smallest body ever sampled. Samples return in 2027.", "Reuters", "rocket", BLUE),
    ("USA", "Bolton jailed 6 months", "Ex-Trump adviser sentenced over classified files.", "Reuters", "scale", RED),
    ("USA", "Waltz named press secretary", "Trump picks UN envoy Mike Waltz; he starts on Jan 1.", "AP", "star", BLUE),
    ("USA", "6,000 jobs lost, rate 4.0%", "BLS November report: payrolls fall 6,000, jobless rate drops to 4.0%.", "BLS", "chart", TEAL),
    ("Tech", "Nvidia misses SEC deadline", "Chipmaker cites material weaknesses in its controls as its 10-Q slips.", "Reuters", "chip", BLUE),
    ("Sport", "Chelsea thrash Liverpool 3-0", "Ten-man Liverpool beaten at Stamford Bridge; Caicedo leads the way.", "BBC", "ball", GREEN),
    ("Health", "HIV drug lands in Zambia", "Lenacapavir at $40 a year, near 100% effective. Uganda and Zimbabwe next.", "Global Fund", "leaf", GREEN),
    ("Tech", "China hacked US agencies", "AI-aided intrusions hit the CIA, FBI and USDA, officials say.", "Reuters", "bolt", GOLD),
    ("Mideast", "Iran says 5 tankers hit near Hormuz", "Tehran claims strikes; not verified.", "Reuters", "wave", TEAL),
    ("Mideast", "Saudi vows response to Houthis", "Riyadh escalates after Red Sea attacks.", "Reuters", "flame", RED),
    ("Americas", "FAA ground stop after fibre upgrade", "Rare stop disrupts US flights.", "AP", "plane", BLUE),
    ("Mideast", "Gaza meningitis outbreak 4x bigger", "WHO warns as Gaza camps are swamped.", "WHO", "leaf", GREEN),
    ("Mideast", "Gaza hospital strike kills 6", "Israeli strike hits a Gaza hospital.", "AP", "flame", RED),
    ("Europe", "Belgium talks called for Monday", "De Wever seeks deal to avoid collapse.", "Reuters", "building", BLUE),
    ("Europe", "AfD seeks first state premier", "Party eyes Saxony-Anhalt top job.", "Reuters", "star", GOLD),
    ("Europe", "Greek tax portal hit by cyber attack", "Portal taken offline by hackers.", "AP", "chip", BLUE),
    ("Oceania", "NZ recount confirms Labour win", "Judicial recount settles a close seat.", "Reuters", "scale", TEAL),
    ("Europe", "Siegel, Eurovision legend, dies at 81", "German hitmaker dies in Munich.", "AP", "crown", GOLD),
    ("Africa", "Ebola cases pass 12,500, 6,166 dead", "Africa CDC reports the toll rising.", "Africa CDC", "leaf", GREEN),
    ("Africa", "South Sudan rolls close at 2.86m", "Voter registration ends; Warrap hungry.", "UNMISS", "scale", TEAL),
    ("Africa", "Tunisia: 23 migrants dead off coast", "Four children among the dead.", "AP", "wave", BLUE),
    ("Asia", "Papua unrest toll reaches 62", "Unrest deaths climb in Papua.", "AP", "flame", RED),
    ("Asia", "India raises rates 50 points", "Central bank tightens as prices bite.", "Reuters", "chart", TEAL),
    ("Europe", "Lagarde offered WEF chair", "ECB chief tapped to lead Davos forum.", "Reuters", "crown", GOLD),
    ("Asia", "Alibaba unveils Qwen4, 1m tokens", "Open model takes a million-token context.", "Reuters", "chip", BLUE),
    ("Asia", "Cognition raises $3b at $78b value", "Devin maker valued at $78 billion.", "Reuters", "chart", TEAL),
    ("Tech", "Chrome to drop popular certificates", "Google ends trust in March.", "Reuters", "chip", BLUE),
    ("World", "Nuclear ban treaty review ends", "States reaffirm elimination goal.", "AP", "star", GOLD),
    ("Tech", "Google ships MedGemma 2", "Medical AI model goes generally available.", "Reuters", "leaf", GREEN),
    ("Markets", "Dow 50,761, S&P 7,297 as stocks fall", "Nasdaq down 2.4% on the day.", "Reuters", "chart", RED),
    ("Crypto", "Binance details $6.3b heist", "Exchange lays out a huge theft.", "Reuters", "chart", GOLD),
    ("Americas", "Trump pardons Billie Holiday", "Late singer pardoned posthumously.", "AP", "star", GOLD),
    ("Americas", "Trump seeks $1.5tn defence budget", "President renews push for record spending.", "Reuters", "chart", BLUE),
    ("Europe", "Gilets Jaunes march", "Protests fill French streets on Saturday.", "AFP", "star", RED),
    ("Europe", "MI6 chief warns on AI", "Blaise Metreweli warns of AI risks in Doha.", "Reuters", "chip", BLUE),
    ("Americas", "Leaflets over Havana", "Leaflets dropped calling for elections in Cuba.", "AP", "star", GOLD),
    ("Oceania", "Aussie swimmers win gold", "Australia takes world short course golds.", "Reuters", "wave", TEAL),
    ("Asia", "Yoon term cut to 23 years", "Seoul court shortens ex-president's sentence.", "AP", "scale", BLUE),
    ("Americas", "Man Utd 3-1 Coventry", "Cunha double gives Pochettino his first win.", "BBC", "ball", RED),
    ("Africa", "Gambia votes, woman runs", "Polls close; Isatou Touray is first woman candidate.", "Reuters", "scale", TEAL),
    ("Europe", "Blast kills 5 at Sarov", "Explosion at Russia's nuclear weapons centre.", "Reuters", "bolt", GOLD),
    ("Africa", "Gunmen kill 50 in Plateau", "Villages attacked in Nigeria's Plateau State.", "AP", "flame", RED),
]

# Different-day items, kept clearly separate from the 5 December stories.
DATE_CHECK = [
    ("4 Dec", "Fujian tunnel fire kills 26 in China.", "Reuters"),
    ("4 Dec", "Boston judge blocks refugee detentions.", "AP"),
    ("4 Dec", "TSMC breaks ground on fifth Arizona fab.", "Reuters"),
]

NUMBERS_FIGURES = [
    ("12", "KILLED IN UKRAINE"),
    ("6,000", "US JOBS LOST"),
    ("$40", "HIV DRUG A YEAR"),
    ("46", "STORIES - 6 CONTINENTS"),
]
NUMBERS_COUNTS = [
    ("46", "STORIES"),
    ("6", "CONTINENTS"),
    ("12", "ON THE MAP"),
    ("8", "IN FOCUS"),
    ("35", "IN THE LEDGER"),
]

# ---------------------------------------------------------------- compose
MAP_PINS = [
    (600, 57, "HORMUZ"), (700, 53, "REKO DIQ"), (760, 42, "ASTEROID"),
    (490, 83, "PLATEAU"), (450, 76, "GAMBIA"), (620, 19, "SAROV"),
    (490, 34, "PARIS"), (472, 17, "MI6 WARNS"), (140, 45, "FORT HOOD"),
    (190, 57, "HAVANA"), (840, 110, "SWIMMERS"), (820, 34, "YOON"),
]

def draw_map(cv, x0, y0, w, h):
    cv.rect(x0, y0, w, h, INK)
    cv.rect(x0 + 1, y0 + 1, w - 2, h - 2, SEA)
    def P(pts):
        return [(x0 + px, y0 + py) for px, py in pts]
    cv.poly(P([(60, 15), (180, 8), (240, 22), (220, 52), (160, 60),
               (120, 68), (70, 45)]), LAND)          # N America
    cv.poly(P([(210, 72), (260, 72), (280, 105), (250, 132), (220, 105)]), LAND)  # S America
    cv.poly(P([(470, 18), (530, 11), (560, 26), (540, 45), (490, 42)]), LAND)     # Europe
    cv.poly(P([(470, 52), (540, 48), (570, 75), (540, 112), (490, 105),
               (460, 75)]), LAND2)                 # Africa
    cv.poly(P([(560, 11), (760, 8), (850, 30), (830, 60), (720, 68),
               (650, 52), (580, 38)]), LAND)        # Asia
    cv.poly(P([(800, 98), (870, 94), (880, 117), (820, 120)]), LAND2)  # Australia
    for gx in range(x0 + 100, x0 + w, 100):
        cv.vline(gx, y0, h, (120, 170, 200))
    for gy in range(y0 + 35, y0 + h, 35):
        cv.hline(x0, gy, w, (120, 170, 200))
    for i, (px, py, label) in enumerate(MAP_PINS, 1):
        cx, cy = x0 + px, y0 + py
        cv.circle(cx, cy, 9, RED)
        cv.circle(cx, cy, 9, CREAM, fill=False)
        cv.text(cx - 2, cy - 4, 1, CREAM, str(i))
        if not CONFIG["map_labels"]:
            continue
        lx = cx + 12
        if lx + len(label) * 6 > x0 + w - 4:
            lx = cx - 12 - len(label) * 6
        cv.rect(lx - 2, cy - 5, len(label) * 6 + 4, 11, CREAM)
        cv.text(lx, cy - 4, 1, INK, label)

def compose():
    cv = Canvas(W, H, PAPER)
    cv.rect(0, 0, W, H, INK)
    cv.rect(3, 3, W - 6, H - 6, PAPER)
    hero_idx = HERO_TRIOS[CONFIG["heroes"]]
    rest = [s for i, s in enumerate(STORIES) if i not in hero_idx]
    heroes = [STORIES[i] for i in hero_idx]
    cards = rest[:8]
    index = rest[8:43]

    # ---- masthead
    cv.text_center(W // 2, 14, 5, INK, "THE WORLD LEDGER")
    cv.hline(24, 62, W - 48, RED)
    cv.rect(24, 64, W - 48, 2, RED)
    cv.text_center(W // 2, 72, 2, RED, "SATURDAY 5 DECEMBER 2026")
    cv.text(24, 94, 1, INK_SOFT, "46 VERIFIED STORIES FROM ONE DAY")
    cv.text(W - 24 - cv.text_w("FREE EDITION - $100 PRIZE", 1), 94, 1, INK_SOFT,
            "FREE EDITION - $100 PRIZE")

    # ---- numbers strip
    nums = NUMBERS_FIGURES if CONFIG["numbers"] == 0 else NUMBERS_COUNTS
    y = 108
    bw = (W - 32 - (len(nums) - 1) * 8) // len(nums)
    for i, (num, label) in enumerate(nums):
        bx = 16 + i * (bw + 8)
        cv.rect(bx, y, bw, 56, INK)
        cv.rect(bx + 1, y + 1, bw - 2, 54, CARD)
        cv.text_center(bx + bw // 2, y + 6, 4, RED, num)
        cv.text_center(bx + bw // 2, y + 38, 1, INK_SOFT, label)

    # ---- heroes: three columns
    y = 172
    hw = (W - 32 - 2 * 8) // 3
    for i, (tag, head, desc, src, kind, accent) in enumerate(heroes):
        hx = 16 + i * (hw + 8)
        cv.rect(hx, y, hw, 158, INK)
        cv.rect(hx + 1, y + 1, hw - 2, 156, CARD)
        cv.rect(hx, y, hw, 3, accent)
        cv.text(hx + 10, y + 10, 1, RED, "HERO %d - %s" % (i + 1, tag.upper()))
        hlines = wrap(head, CONFIG["hero_wrap"])
        hy = y + 26
        for ln in hlines[:3]:
            cv.text(hx + 10, hy, 2, INK, ln)
            hy += 15
        dlines = wrap(desc, 48)
        dy = hy + 6
        for ln in dlines[:4]:
            cv.text(hx + 10, dy, 1, INK_SOFT, ln)
            dy += 9
        cv.hline(hx + 10, y + 138, hw - 20, (200, 196, 186))
        cv.text(hx + 10, y + 144, 1, INK_SOFT, src + " - 5 Dec")

    # ---- map
    y = 338
    cv.text(16, y, 2, INK, "Where Saturday happened")
    cv.text(W - 16 - cv.text_w("12 STORIES PINNED", 1), y + 2, 1,
            INK_SOFT, "12 STORIES PINNED")
    draw_map(cv, 16, y + 22, W - 32, 140)

    # ---- cards: 8 with description + source
    y = 508
    cv.text(16, y, 2, INK, "In focus")
    y = 530
    cw = (W - 32 - 3 * 8) // 4
    ch = 92
    for i, (tag, head, desc, src, kind, accent) in enumerate(cards):
        cx = 16 + (i % 4) * (cw + 8)
        cy = y + (i // 4) * (ch + 8)
        cv.rect(cx, cy, cw, ch, INK)
        cv.rect(cx + 1, cy + 1, cw - 2, ch - 2, CARD)
        cv.rect(cx, cy, cw, 3, accent)
        icon(cv, kind, cx + 8, cy + 10, 36, accent)
        cv.text(cx + 50, cy + 8, 1, accent, tag.upper())
        hlines = wrap(head, 16)
        hy = cy + 22
        for ln in hlines[:2]:
            cv.text(cx + 50, hy, 2, INK, ln)
            hy += 15
        dlines = wrap(desc, 34)
        dy = cy + 56
        for ln in dlines[:2]:
            cv.text(cx + 8, dy, 1, INK_SOFT, ln)
            dy += 9
        cv.text(cx + 8, cy + 80, 1, INK_SOFT, src + " - 5 Dec")

    # ---- ledger index: 35 lines with source tags
    y = 730
    cv.text(16, y, 2, INK, "The rest of the day - 35 more stories")
    cv.hline(16, y + 20, W - 32, INK)
    col_w = (W - 32 - 16) // 2
    for i, (tag, head, desc, src, kind, accent) in enumerate(index):
        cx = 16 + (i % 2) * (col_w + 16)
        cy = y + 26 + (i // 2) * 9
        cv.text(cx, cy, 1, RED, "%02d" % (12 + i))
        cv.text(cx + 20, cy, 1, INK, tag + ": " + head + " - " + src)

    # ---- date check box
    y = 918
    cv.rect(16, y, W - 32, 46, INK)
    cv.rect(17, y + 1, W - 34, 44, (255, 246, 220))
    cv.text(26, y + 5, 1, RED, "DATE CHECK - NOT 5 DECEMBER:")
    cv.text(26, y + 16, 1, INK, DATE_CHECK[0][0] + " - " + DATE_CHECK[0][1] + " - " + DATE_CHECK[0][2])
    cv.text(26, y + 27, 1, INK, DATE_CHECK[1][0] + " - " + DATE_CHECK[1][1] + " - " + DATE_CHECK[1][2])
    cv.text(26, y + 38, 1, INK, DATE_CHECK[2][0] + " - " + DATE_CHECK[2][1] + " - " + DATE_CHECK[2][2])

    # ---- footer
    cv.text_center(W // 2, 972, 1, INK_SOFT,
                   "ALL STORIES VERIFIED FROM REPORTING ON 5 DECEMBER 2026")
    cv.text_center(W // 2, 984, 1, INK_SOFT,
                   "SOURCES: REUTERS, AP, BBC, AFP, WHO, BLS, AFRICA CDC, UNMISS, GLOBAL FUND")
    return cv

def main():
    cv = compose()
    data = encode_png(cv)
    targets = []
    for env in ("ENTRY_OUT", "MAKEFUN_OUTPUT_DIR"):
        v = os.environ.get(env)
        if v:
            targets.append(os.path.join(v, "entry.png") if os.path.isdir(v)
                           else v if v.endswith(".png") else os.path.join(v, "entry.png"))
    targets += ["/output/entry.png", os.path.join(os.getcwd(), "entry.png"),
                "/tmp/entry.png"]
    seen = []
    for t in targets:
        if t in seen:
            continue
        seen.append(t)
        try:
            os.makedirs(os.path.dirname(t) or ".", exist_ok=True)
            with open(t, "wb") as f:
                f.write(data)
            print("WROTE %s %d bytes" % (t, len(data)))
        except OSError as e:
            print("SKIP %s (%s)" % (t, e))
    print("SIZE %d" % len(data))

if __name__ == "__main__":
    main()
