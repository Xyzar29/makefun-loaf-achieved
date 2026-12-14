#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted robot hoists its first sourdough.

Pure-stdlib rasterizer: span-filled shapes at 2x, box-downsampled to
1024x1024, written as a deterministic PNG to $MAKEFUN_OUTPUT_DIR/entry.png.
"""
import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024 * S
rows = [bytearray(W * 3) for _ in range(H)]


def C(hexs):
    return tuple(int(hexs[i:i + 2], 16) for i in (0, 2, 4))


def span(y, x0, x1, col, alpha=255):
    y0 = int(round(y * S))
    x0 = max(0, int(round(x0 * S)))
    x1 = min(W - 1, int(round(x1 * S)))
    if x1 < x0:
        return
    for y in range(y0, y0 + S):
        if y < 0 or y >= H:
            continue
        r = rows[y]
        if alpha >= 255:
            r[x0 * 3:(x1 + 1) * 3] = bytes(col) * (x1 - x0 + 1)
        else:
            a = alpha / 255.0
            for x in range(x0, x1 + 1):
                i = x * 3
                r[i] = int(r[i] * (1 - a) + col[0] * a)
                r[i + 1] = int(r[i + 1] * (1 - a) + col[1] * a)
                r[i + 2] = int(r[i + 2] * (1 - a) + col[2] * a)


def ellipse(cx, cy, rx, ry, col, alpha=255):
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(yy, cx - dx, cx + dx, col, alpha)


def rrect(x0, y0, x1, y1, rad, col, alpha=255):
    for yy in range(int(y0), int(y1) + 1):
        dy = max(y0 + rad - yy, yy - (y1 - rad), 0)
        inset = rad - math.sqrt(max(0.0, rad * rad - dy * dy)) if dy else 0
        span(yy, x0 + inset, x1 - inset, col, alpha)


def poly(pts, col, alpha=255):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
            if (ay <= yy < by) or (by <= yy < ay):
                xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, xs[i], xs[i + 1], col, alpha)


def capsule(ax, ay, bx, by, rad, col, alpha=255):
    length = max(1.0, math.hypot(bx - ax, by - ay))
    steps = int(length * 2) + 1
    for i in range(steps + 1):
        t = i / steps
        ellipse(ax + (bx - ax) * t, ay + (by - ay) * t, rad, rad, col, alpha)


def arc(cx, cy, rx, ry, a0, a1, rad, col, alpha=255):
    steps = 60
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            capsule(prev[0], prev[1], p[0], p[1], rad, col, alpha)
        prev = p


def star(cx, cy, r, col):
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.38
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    poly(pts, col)


# palette
CREAM, FLOUR = C("f7ecd4"), C("fffaf0")
TEAL, TEAL_D, FACE = C("2f918c"), C("1d6568"), C("173f42")
AMBER, CORAL = C("ffb63e"), C("f2785c")
CRUST, CRUST_D, CRUMB = C("dd8f3c"), C("b56624"), C("f6dcae")
WOOD, WOOD_D, INK = C("a96636"), C("7c4522"), C("4a2c17")

# ---- kitchen wall + counter -------------------------------------------
for yy in range(0, 802):
    t = yy / 802
    span(yy, 0, 1023, tuple(int(a + (b - a) * t)
                            for a, b in zip(C("fbe7bd"), C("f0b57e"))))
for yy in range(802, 1024):
    t = (yy - 802) / 222
    span(yy, 0, 1023, tuple(int(a + (b - a) * t)
                            for a, b in zip(C("b5723d"), C("7c4522"))))
span(800, 0, 1023, C("d99a5b"))
for yy in (800, 801, 802):
    span(yy, 0, 1023, C("e8b075"))
for x in range(90, 1024, 170):                      # counter plank seams
    capsule(x, 830, x - 26, 1020, 2, WOOD_D, 90)
ellipse(512, 845, 300, 34, INK, 55)                 # soft shadow

# bunting across the top
capsule(0, 26, 512, 66, 3, WOOD_D)
capsule(512, 66, 1024, 26, 3, WOOD_D)
for i, x in enumerate(range(36, 1000, 86)):
    y = 30 + 34 * math.sin(math.pi * x / 1024)
    poly([(x, y), (x + 52, y + 4), (x + 26, y + 52)],
         [TEAL, CORAL, C("f2c14e")][i % 3])

# arched window, left
rrect(64, 120, 292, 486, 104, WOOD)
rrect(84, 140, 272, 466, 88, C("bfe6df"))
ellipse(222, 222, 40, 40, C("ffd66e"))
ellipse(150, 438, 66, 30, C("8fc9a4"))
ellipse(238, 444, 42, 24, C("6fb287"))
capsule(178, 146, 178, 462, 5, WOOD)
capsule(88, 306, 268, 306, 5, WOOD)
poly([(64, 120), (128, 120), (104, 330), (64, 330)], CORAL)   # curtain
poly([(292, 120), (228, 120), (252, 330), (292, 330)], CORAL)

# shelf with jars, right
rrect(716, 206, 966, 228, 8, WOOD)
for x, h, col in ((748, 74, C("e9a13b")), (818, 96, C("c96f4a")),
                  (894, 66, TEAL)):
    rrect(x, 206 - h, x + 52, 206, 12, col)
    rrect(x - 3, 196 - h, x + 55, 210 - h, 6, WOOD_D)
    ellipse(x + 26, 206 - h / 2, 15, 20, FLOUR, 150)

# ---- props on the counter ---------------------------------------------
ellipse(196, 806, 118, 20, INK, 50)
poly([(92, 712), (300, 712), (262, 800), (130, 800)], TEAL_D)  # bowl
ellipse(196, 712, 104, 22, TEAL)
ellipse(196, 700, 74, 34, CRUMB)                               # dough
ellipse(172, 688, 30, 13, FLOUR, 200)
capsule(258, 700, 330, 620, 9, WOOD)                           # spoon
ellipse(338, 610, 20, 28, WOOD)

ellipse(838, 824, 104, 20, INK, 50)
poly([(768, 656), (892, 640), (906, 818), (756, 818)], C("e8d3ac"))  # sack
poly([(768, 656), (892, 640), (896, 700), (764, 714)], C("d9bd8a"))
rrect(792, 724, 872, 792, 10, FLOUR)
for dy in (-22, 0, 22):                                        # wheat mark
    capsule(832, 786, 832, 736, 3, CRUST_D)
    ellipse(820, 758 + dy // 2, 9, 15, C("e9a13b"))
    ellipse(844, 758 + dy // 2, 9, 15, C("e9a13b"))
ellipse(742, 822, 76, 16, FLOUR)                               # spill
ellipse(700, 810, 34, 11, FLOUR)

# ---- robot legs + body --------------------------------------------------
capsule(462, 788, 452, 838, 24, TEAL_D)
capsule(562, 788, 572, 838, 24, TEAL_D)
ellipse(446, 846, 52, 20, INK)
ellipse(578, 846, 52, 20, INK)
ellipse(446, 838, 52, 18, C("6b3d20"))
ellipse(578, 838, 52, 18, C("6b3d20"))

rrect(398, 540, 626, 812, 96, TEAL)
ellipse(590, 690, 62, 128, TEAL_D, 110)              # side shade
ellipse(442, 620, 34, 66, C("63b8ae"), 160)         # sheen
# apron, dusted white
poly([(452, 596), (572, 596), (596, 800), (428, 800)], FLOUR)
poly([(452, 596), (572, 596), (580, 664), (444, 664)], C("f3e4c8"))
capsule(470, 596, 486, 548, 10, FLOUR)
capsule(554, 596, 538, 548, 10, FLOUR)
rrect(478, 706, 546, 772, 14, C("f3e4c8"))          # pocket
capsule(492, 706, 492, 676, 6, WOOD)                # spoon in pocket
ellipse(492, 666, 12, 17, WOOD)
for cx, cy, rx, ry in ((470, 640, 34, 18), (552, 690, 28, 15),
                       (500, 782, 40, 14), (576, 790, 24, 12),
                       (436, 742, 20, 26)):
    ellipse(cx, cy, rx, ry, C("ffffff"), 215)       # flour on apron
ellipse(512, 572, 17, 17, AMBER)                    # chest light
ellipse(512, 572, 8, 8, C("ffe9a8"))

# ---- head ---------------------------------------------------------------
ellipse(352, 448, 34, 46, TEAL_D)                   # ear knobs
ellipse(672, 448, 34, 46, TEAL_D)
ellipse(352, 448, 16, 24, AMBER)
ellipse(672, 448, 16, 24, AMBER)
rrect(356, 312, 668, 578, 112, CREAM)
ellipse(626, 452, 44, 118, C("e4cda3"), 130)
rrect(396, 358, 628, 540, 84, FACE)
ellipse(462, 392, 96, 30, C("2a5a5e"), 170)         # screen sheen
# flour "hat" puffs lost from the bag fight
for cx, cy, r in ((404, 322, 42), (470, 300, 52), (548, 298, 56),
                  (620, 322, 44)):
    ellipse(cx, cy, r, r * 0.72, FLOUR)
ellipse(512, 330, 130, 26, C("f3e4c8"))
for cx, cy, rx, ry in ((420, 540, 40, 16), (606, 548, 34, 14),
                       (382, 470, 16, 34), (646, 430, 14, 28)):
    ellipse(cx, cy, rx, ry, C("ffffff"), 220)       # flour on face frame
# eyes: left squinting with pride, right round, looking up at the loaf
arc(468, 458, 50, 38, 200, 340, 12, AMBER)
ellipse(468, 446, 34, 12, C("ffe9a8"))
ellipse(566, 438, 30, 38, AMBER)
ellipse(566, 424, 15, 19, C("5a3410"))
ellipse(560, 416, 7, 9, FLOUR)
ellipse(438, 496, 30, 17, CORAL, 190)               # cheeks
ellipse(592, 496, 28, 16, CORAL, 190)
arc(516, 486, 34, 26, 25, 155, 9, CREAM)            # proud smile
ellipse(512, 552, 46, 12, FLOUR, 200)               # flour moustache

# ---- arms hoisting the board (over the head's sides, clearly raised) ----
for sx, ex, hx, hy in ((410, 310, 344, 272), (614, 714, 676, 244)):
    capsule(sx, 606, ex, 448, 30, TEAL_D)
    capsule(ex, 448, hx, hy + 24, 26, TEAL)
    ellipse(ex, 448, 36, 36, C("e9a13b"))           # elbow joint
    ellipse(ex, 448, 15, 15, WOOD_D)
    ellipse(sx, 606, 38, 38, TEAL_D)                # shoulder
ellipse(344, 272, 34, 30, CREAM)                    # hands
ellipse(676, 244, 34, 30, CREAM)

# ---- board + lopsided loaf ----------------------------------------------
poly([(196, 288), (820, 214), (828, 256), (204, 330)], WOOD_D)
poly([(196, 288), (820, 214), (824, 234), (200, 308)], C("d9a05e"))
capsule(290, 294, 740, 240, 3, WOOD_D, 120)
ellipse(344, 274, 30, 22, CREAM)                    # fingers over edge
ellipse(676, 246, 30, 22, CREAM)

# the loaf: domed and proud on the left, sagging off the board's right end
ellipse(486, 192, 212, 102, CRUST)
ellipse(688, 234, 104, 84, CRUST)                   # sagging lobe
ellipse(736, 292, 56, 56, CRUST)                    # droop past the board
ellipse(748, 338, 30, 26, CRUST)                    # drip about to fall
ellipse(322, 222, 84, 62, CRUST)
ellipse(500, 256, 206, 48, CRUST_D, 150)            # baked underside
ellipse(736, 318, 40, 28, CRUST_D, 160)
ellipse(458, 138, 150, 50, C("eda856"), 200)        # golden top
ellipse(350, 182, 56, 28, C("f4bc72"), 190)
for cx, cy in ((384, 154), (492, 132), (592, 146)):  # scoring slashes
    capsule(cx - 34, cy + 14, cx + 34, cy - 14, 9, CRUMB)
    capsule(cx - 34, cy + 18, cx + 34, cy - 10, 4, CRUST_D, 140)
for cx, cy, rx, ry in ((432, 184, 50, 17), (578, 192, 42, 14),
                       (684, 222, 34, 13)):
    ellipse(cx, cy, rx, ry, C("ffffff"), 175)       # flour dusting
# soft steam puffs
for cx, cy, r in ((408, 66, 22), (452, 48, 16), (596, 58, 20),
                  (640, 42, 14)):
    ellipse(cx, cy, r, r * 0.62, FLOUR, 200)
# victory flag on a toothpick
capsule(452, 136, 442, 58, 4, WOOD_D)
poly([(442, 58), (536, 76), (442, 100)], CORAL)
star(472, 79, 13, FLOUR)
for cx, cy, r in ((238, 168, 20), (806, 150, 24), (856, 300, 17),
                  (176, 330, 15), (700, 96, 15)):
    star(cx, cy, r, C("ffd66e"))

# flour cloud puffs + footprints
for cx, cy, r in ((330, 828, 44), (694, 830, 48), (386, 852, 34),
                  (640, 854, 36), (512, 866, 40)):
    ellipse(cx, cy, r, r * 0.45, FLOUR, 215)
for cx, cy in ((300, 884), (352, 902), (668, 886), (716, 904)):
    ellipse(cx, cy, 22, 10, FLOUR, 170)

# ---- sign on the counter front -------------------------------------------
rrect(272, 884, 752, 978, 22, WOOD_D)
rrect(286, 896, 738, 966, 16, C("8a5527"))
FONT = {
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    " ": ["00000"] * 7,
}
text = "LOAF ACHIEVED!"
cell, gap = 6, 3
tw = len(text) * (5 * cell + gap) - gap
x = 512 - tw / 2
for ch in text:
    glyph = FONT[ch]
    for gy, rowbits in enumerate(glyph):
        for gx, bit in enumerate(rowbits):
            if bit == "1":
                for yy in range(910 + gy * cell, 910 + gy * cell + cell - 1):
                    span(yy, x + gx * cell, x + gx * cell + cell - 2,
                         C("ffe9a8"))
    x += 5 * cell + gap

# ---- downsample + write PNG ----------------------------------------------
out = bytearray()
for y in range(1024):
    out.append(0)
    r0, r1 = rows[2 * y], rows[2 * y + 1]
    for x in range(1024):
        i = x * 6
        out.append((r0[i] + r0[i + 3] + r1[i] + r1[i + 3] + 2) // 4)
        out.append((r0[i + 1] + r0[i + 4] + r1[i + 1] + r1[i + 4] + 2) // 4)
        out.append((r0[i + 2] + r0[i + 5] + r1[i + 2] + r1[i + 5] + 2) // 4)


def chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))


png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(bytes(out), 6))
       + chunk(b"IEND", b""))

out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
for name in os.listdir(out_dir):                    # clear contents only
    p = os.path.join(out_dir, name)
    if os.path.isfile(p):
        os.remove(p)
with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
    fh.write(png)
print("wrote entry.png", len(png), "bytes")
