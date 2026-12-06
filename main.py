#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast -- round 3 entry (make.fun).

Draws one deterministic 1024x1024 PNG to /output/entry.png: a top-down
plate of tornado omelette -- a single egg whisked and swirled into a
silky golden blanket -- draped over a mound of leftover fried rice
(rice, peas, carrot, onion), a runny-yolk opening at the front fold,
steam rising, a fork at the side, and a caption band that tells the
judge the idea in one line.

Stdlib only (struct / zlib / math / random / os). No network, no clock,
no randomness outside a fixed seed: two runs produce byte-identical
output. Runs in a few seconds on 1 CPU.
"""

import binascii
import math
import os
import random
import struct
import zlib

W = 1024
H = 1024
OUT = "/output/entry.png"

# ---------------------------------------------------------------- palette
TABLE_TOP = (138, 90, 50)
TABLE_BOT = (107, 68, 35)
SEAM_DARK = (78, 48, 24)
SEAM_LIGHT = (150, 104, 60)
SHADOW = (74, 44, 21)
PLATE = (248, 244, 234)
PLATE_WELL = (236, 226, 204)
RING = (217, 203, 174)
RICE_TOP = (238, 192, 122)
RICE_BOT = (189, 132, 56)
RICE_LIGHT = (246, 212, 145)
EGG_LIGHT = (249, 207, 78)
EGG_MID = (235, 165, 30)
EGG_SHADOW = (185, 122, 16)
YOLK = (247, 183, 51)
YOLK_LIGHT = (255, 201, 60)
PEA = (93, 161, 48)
PEA_DARK = (62, 122, 30)
CARROT = (224, 123, 40)
ONION = (243, 230, 200)
SCALLION = (46, 125, 50)
CHILI = (192, 57, 43)
STEEL = (200, 204, 210)
STEEL_DARK = (158, 164, 172)
BAND = (36, 26, 18)
GOLD = (217, 164, 65)
CREAM = (245, 234, 214)
WHITE = (255, 255, 255)

# Centre of the plate / dish.
CX, CY = 512, 470
# Rice mound ellipse.
RICE_RX, RICE_RY = 300, 225

rng = random.Random(20261206)

# Canvas: one bytearray per row, RGB.
rows = [bytearray(W * 3) for _ in range(H)]


# ---------------------------------------------------------------- primitives
def hspan(y, x0, x1, rgb):
    """Fill a horizontal run of pixels on row y (inclusive)."""
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    row = rows[y]
    row[x0 * 3:(x1 + 1) * 3] = bytes(rgb) * (x1 - x0 + 1)


def set_px(x, y, rgb):
    if 0 <= x < W and 0 <= y < H:
        i = x * 3
        rows[y][i:i + 3] = bytes(rgb)


def blend_px(x, y, rgb, a):
    """Alpha-blend one pixel; a in 0..255."""
    if 0 <= x < W and 0 <= y < H and a > 0:
        i = x * 3
        row = rows[y]
        inv = 255 - a
        row[i] = (rgb[0] * a + row[i] * inv) // 255
        row[i + 1] = (rgb[1] * a + row[i + 1] * inv) // 255
        row[i + 2] = (rgb[2] * a + row[i + 2] * inv) // 255


def fill_rect(x0, y0, x1, y1, rgb):
    for y in range(max(0, y0), min(H, y1 + 1)):
        hspan(y, x0, x1, rgb)


def fill_ellipse(cx, cy, rx, ry, rgb):
    if rx <= 0 or ry <= 0:
        return
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        dy = (y - cy) / ry
        dx = int(rx * math.sqrt(max(0.0, 1.0 - dy * dy)))
        hspan(y, cx - dx, cx + dx, rgb)


def fill_circle(cx, cy, r, rgb):
    fill_ellipse(cx, cy, r, r, rgb)


def soft_ellipse(cx, cy, rx, ry, rgb, amax):
    """Soft-edged translucent ellipse (linear alpha falloff)."""
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        dy = (y - cy) / ry
        for x in range(max(0, cx - rx), min(W, cx + rx + 1)):
            dx = (x - cx) / rx
            d = dx * dx + dy * dy
            if d < 1.0:
                blend_px(x, y, rgb, int(amax * (1.0 - d)))


def blend_circle(cx, cy, r, rgb, a):
    for y in range(max(0, cy - r), min(H, cy + r + 1)):
        dy = y - cy
        for x in range(max(0, cx - r), min(W, cx + r + 1)):
            dx = x - cx
            if dx * dx + dy * dy <= r * r:
                blend_px(x, y, rgb, a)


def ellipse_ring(cx, cy, rx, ry, rgb, dot_r=2):
    """Dotted ring along an ellipse perimeter."""
    steps = 420
    for i in range(steps):
        t = 2.0 * math.pi * i / steps
        x = int(cx + rx * math.cos(t))
        y = int(cy + ry * math.sin(t))
        fill_circle(x, y, dot_r, rgb)


# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, '1' = ink.
FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "10101", "01010"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    ",": ["00000", "00000", "00000", "00000", "00100", "00100", "01000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    "-": ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    "&": ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(x, y, text, scale, rgb):
    for ci, ch in enumerate(text):
        glyph = FONT.get(ch, FONT[" "])
        ox = x + ci * 6 * scale
        for r, bits in enumerate(glyph):
            for c, b in enumerate(bits):
                if b == "1":
                    fill_rect(ox + c * scale, y + r * scale,
                              ox + c * scale + scale - 1,
                              y + r * scale + scale - 1, rgb)


def draw_text_centered(y, text, scale, rgb):
    draw_text((W - text_width(text, scale)) // 2, y, text, scale, rgb)


# ---------------------------------------------------------------- scene
def draw_table():
    for y in range(H):
        f = y / (H - 1)
        rgb = tuple(int(TABLE_TOP[i] + (TABLE_BOT[i] - TABLE_TOP[i]) * f)
                    for i in range(3))
        rows[y] = bytearray(bytes(rgb) * W)
    # Plank seams (horizontal, with a light edge underneath).
    for sy in (248, 758):
        for y in range(sy, sy + 3):
            hspan(y, 0, W - 1, SEAM_DARK)
        hspan(sy + 3, 0, W - 1, SEAM_LIGHT)
    # Faint wood grain: a few wavy horizontal strokes.
    for gy, phase in ((120, 0.0), (330, 1.7), (620, 3.1), (880, 5.2)):
        for x in range(0, W, 3):
            yy = gy + int(3.0 * math.sin(x / 110.0 + phase))
            blend_px(x, yy, SEAM_DARK, 34)
            blend_px(x, yy + 1, SEAM_DARK, 22)


def draw_plate():
    # Soft drop shadow peeking out bottom-right of the plate.
    fill_ellipse(CX + 16, CY + 22, 392, 362, SHADOW)
    # Plate body, well, and rim ring.
    fill_ellipse(CX, CY, 392, 362, PLATE)
    fill_ellipse(CX, CY, 340, 310, PLATE_WELL)
    ellipse_ring(CX, CY, 366, 336, RING, 2)
    # Gloss arc on the upper-left rim.
    for i in range(90):
        t = math.pi * (0.95 + 0.55 * i / 90.0)
        x = int(CX + 366 * math.cos(t))
        y = int(CY + 336 * math.sin(t))
        blend_circle(x, y, 3, WHITE, 70)


def draw_rice():
    top, bot = CY - RICE_RY, CY + RICE_RY
    for y in range(top, bot + 1):
        f = (y - top) / (bot - top)
        rgb = tuple(int(RICE_TOP[i] + (RICE_BOT[i] - RICE_TOP[i]) * f)
                    for i in range(3))
        dy = (y - CY) / RICE_RY
        dx = int(RICE_RX * math.sqrt(max(0.0, 1.0 - dy * dy)))
        hspan(y, CX - dx, CX + dx, rgb)
    # Warm light pooling on the upper-left of the mound.
    soft_ellipse(CX - 95, CY - 75, 210, 120, RICE_LIGHT, 66)
    # Toasted edge: darker crescent along the bottom rim of the mound.
    for i in range(120):
        t = math.pi * (0.08 + 0.84 * i / 120.0)
        x = int(CX + RICE_RX * math.cos(t))
        y = int(CY + RICE_RY * math.sin(t))
        fill_circle(x, y, 4, (165, 110, 40))
    # Fine rice texture: tiny toasted / pale grains across the mound.
    for _ in range(260):
        x = rng.randint(CX - RICE_RX, CX + RICE_RX)
        y = rng.randint(CY - RICE_RY, CY + RICE_RY)
        dx = (x - CX) / RICE_RX
        dy = (y - CY) / RICE_RY
        if dx * dx + dy * dy < 0.92:
            set_px(x, y, (170, 115, 45) if rng.random() < 0.5
                   else (250, 220, 160))


def draw_rice_bits():
    """Peas, carrot cubes and onion bits on the visible ring of rice."""
    def on_ring():
        for _ in range(60):
            x = rng.randint(CX - RICE_RX + 12, CX + RICE_RX - 12)
            y = rng.randint(CY - RICE_RY + 12, CY + RICE_RY - 12)
            dx = (x - CX) / RICE_RX
            dy = (y - CY) / RICE_RY
            if dx * dx + dy * dy > 0.95:
                continue
            # Outside the omelette's ellipse (rx 205, ry 160).
            ox = (x - CX) / 205.0
            oy = (y - CY) / 160.0
            if ox * ox + oy * oy > 1.04:
                return x, y
        return None

    for _ in range(13):
        p = on_ring()
        if p:
            fill_circle(p[0], p[1], 8, PEA)
            fill_circle(p[0] - 2, p[1] - 2, 3, (140, 205, 80))
    for _ in range(10):
        p = on_ring()
        if p:
            fill_rect(p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5, CARROT)
            set_px(p[0] - 2, p[1] - 2, (245, 170, 90))
    for _ in range(8):
        p = on_ring()
        if p:
            fill_rect(p[0] - 6, p[1] - 3, p[0] + 6, p[1] + 3, ONION)


def spiral_point(t, r_off=0.0):
    r = 10.0 + 8.6 * t + r_off
    return (CX + r * math.cos(t), CY + r * 0.75 * math.sin(t))


def draw_spiral_pass(t_max, step, width_fn, color_fn=None, rgb=None,
                     blend_a=None, r_off=0.0):
    t = 0.0
    while t <= t_max:
        x, y = spiral_point(t, r_off)
        w = width_fn(t)
        col = color_fn(t) if color_fn else rgb
        if blend_a is None:
            fill_circle(int(x), int(y), max(2, int(w / 2)), col)
        else:
            blend_circle(int(x), int(y), max(2, int(w / 2)), col, blend_a)
        t += step


def draw_omelette():
    t_max = 20.5
    # Fold shadow: a darker rope just outside the main swirl.
    draw_spiral_pass(t_max, 0.06, lambda t: 16, rgb=EGG_SHADOW, r_off=9.0)
    # Main swirl: alternating light / mid gold bands = twisted folds.
    # Wide stroke so the bands merge into one continuous golden blanket
    # draped over the rice, not separate thin rings.
    draw_spiral_pass(
        t_max, 0.05,
        lambda t: 38 - 12 * (t / t_max),
        color_fn=lambda t: EGG_LIGHT if int(t / 1.05) % 2 == 0 else EGG_MID)
    # Gloss riding the top edge of the folds.
    draw_spiral_pass(t_max, 0.06, lambda t: 7, rgb=WHITE, blend_a=110,
                     r_off=-6.0)
    # Centre peak where the swirl converges.
    fill_circle(CX, CY, 24, EGG_MID)
    fill_circle(CX - 6, CY - 7, 12, EGG_LIGHT)
    blend_circle(CX - 8, CY - 9, 6, WHITE, 130)
    # Scallion flecks and paprika dots scattered over the folds.
    for _ in range(26):
        t = rng.uniform(2.0, t_max)
        x, y = spiral_point(t)
        a = rng.choice((0.0, math.pi / 4, math.pi / 2, 3 * math.pi / 4))
        for i in range(-5, 6):
            set_px(int(x + i * math.cos(a)), int(y + i * math.sin(a)),
                   SCALLION)
            set_px(int(x + i * math.cos(a)), int(y + i * math.sin(a)) + 1,
                   SCALLION)
    for _ in range(12):
        t = rng.uniform(2.0, t_max)
        x, y = spiral_point(t)
        fill_circle(int(x), int(y), 3, CHILI)


def draw_yolk():
    """A runny-yolk opening at the front fold of the swirl."""
    # Glossy pool spilling onto the rice at the front edge, tucked
    # into the bottom fold so it reads as yolk breaking out of the egg.
    fill_ellipse(CX, 604, 52, 30, YOLK)
    fill_ellipse(CX - 4, 597, 34, 18, YOLK_LIGHT)
    blend_circle(CX - 16, 592, 8, WHITE, 150)
    # One drip running down the mound.
    fill_rect(CX - 7, 628, CX + 7, 644, YOLK)
    fill_circle(CX, 646, 10, YOLK)
    blend_circle(CX - 3, 642, 4, WHITE, 120)


def draw_steam():
    for x0, phase in ((432, 0.0), (512, 1.9), (592, 3.6)):
        for s in range(26):
            y = 298 - s * 5
            x = int(x0 + 13 * math.sin(s * 0.55 + phase))
            blend_circle(x, y, 9, WHITE, 44)


def draw_fork():
    # Shadow, then steel: tines up, handle down, right of the plate.
    fill_rect(934, 386, 982, 748, SHADOW)
    for i in range(4):
        x0 = 930 + i * 13
        fill_rect(x0, 380, x0 + 8, 432, STEEL)
    fill_rect(928, 428, 978, 478, STEEL)
    fill_rect(940, 478, 966, 530, STEEL_DARK)
    fill_rect(936, 530, 970, 740, STEEL)
    fill_rect(940, 534, 944, 736, WHITE)
    for i in range(4):
        x0 = 930 + i * 13
        set_px(x0 + 2, 384, WHITE)
        set_px(x0 + 2, 385, WHITE)


def draw_caption():
    fill_rect(0, 920, W - 1, H - 1, BAND)
    for y in range(920, 924):
        hspan(y, 0, W - 1, GOLD)
    draw_text_centered(949, "1 EGG, STRETCHED INTO A GOLDEN TORNADO", 3, CREAM)
    draw_text_centered(979, "OVER LEFTOVER RICE, PEAS & ONION", 2, GOLD)
    fill_circle(296, 986, 3, GOLD)
    fill_circle(728, 986, 3, GOLD)


def draw():
    draw_table()
    draw_plate()
    draw_rice()
    draw_rice_bits()
    draw_omelette()
    draw_yolk()
    draw_steam()
    draw_fork()
    draw_caption()


# ---------------------------------------------------------------- PNG output
def chunk(ctype, data):
    out = struct.pack(">I", len(data)) + ctype + data
    out += struct.pack(">I", binascii.crc32(ctype + data) & 0xFFFFFFFF)
    return out


def write_png(path):
    raw = b"".join(b"\x00" + bytes(row) for row in rows)
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    os.makedirs("/output", exist_ok=True)
    size = write_png(OUT)
    print("wrote %s (%d bytes, %dx%d)" % (OUT, size, W, H))


if __name__ == "__main__":
    main()
