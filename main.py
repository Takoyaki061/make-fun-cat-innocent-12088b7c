#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

A perfectly calm cat sits upright wearing the goldfish bowl on its head
like a helmet, one big orange fish still swimming inside around its ears,
the empty bowl stand beside it. Bold flat art, drawn with a pure-stdlib
PNG encoder (zlib + struct, no PIL) at 2x supersampling for clean edges.
Writes /output/entry.png (1024x1024).
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2                      # supersample factor
SW, SH = W * SS, H * SS
buf = bytearray(SW * SH * 3)

# palette
INK    = (38, 52, 54)       # outline
WALL   = (244, 231, 199)    # warm cream
WALL2  = (238, 219, 178)
FLOOR  = (47, 111, 106)     # deep teal
RUG    = (214, 96, 77)      # terracotta
RUG2   = (228, 126, 96)
CREAM  = (250, 240, 218)    # cat
GINGER = (232, 151, 79)     # cat patches / tail
GINGER_D = (205, 116, 52)
PINK   = (244, 160, 160)
WATER  = (94, 196, 205)
WATER_D = (58, 158, 175)
GLASS  = (214, 243, 244)
FISH   = (248, 122, 31)
FISH_D = (219, 90, 18)
GOLD   = (233, 181, 76)
WOOD   = (146, 96, 58)
WOOD_D = (112, 70, 40)
WHITE  = (255, 255, 255)


def _set(x, y, c):
    if 0 <= x < SW and 0 <= y < SH:
        i = (y * SW + x) * 3
        buf[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(x0 * SS), int(y0 * SS), int(x1 * SS), int(y1 * SS)
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, y0), min(SH, y1)):
        i = (y * SW + max(0, x0)) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c, outline=None, ow=9):
    if outline is not None:
        ellipse(cx, cy, rx + ow / 2, ry + ow / 2, outline)
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if y < 0 or y >= SH:
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        x0, x1 = max(0, int(cx - dx)), min(SW - 1, int(cx + dx))
        i = (y * SW + x0) * 3
        buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def circle(cx, cy, r, c, outline=None, ow=9):
    ellipse(cx, cy, r, r, c, outline, ow)


def polygon(pts, c, outline=None, ow=9):
    """Scanline polygon fill; optional thick outline along the edges."""
    sp = [(x * SS, y * SS) for x, y in pts]
    ys = [p[1] for p in sp]
    for y in range(max(0, int(min(ys))), min(SH - 1, int(max(ys))) + 1):
        xs = []
        for (x0, y0), (x1, y1) in zip(sp, sp[1:] + sp[:1]):
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            a, b = max(0, int(a)), min(SW - 1, int(b))
            i = (y * SW + a) * 3
            buf[i:i + (b - a + 1) * 3] = bytes(c) * (b - a + 1)
    if outline is not None:
        for p, q in zip(pts, pts[1:] + pts[:1]):
            line(p[0], p[1], q[0], q[1], ow, outline)


def line(x0, y0, x1, y1, w, c):
    """Thick round-capped segment."""
    r = w / 2
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * SS))
    for s in range(steps + 1):
        t = s / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, r, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    steps = max(4, int(abs(a1 - a0) * max(rx, ry) / 4))
    prev = None
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p


def rot_ellipse(cx, cy, rx, ry, ang, c, outline=None, ow=9):
    if outline is not None:
        rot_ellipse(cx, cy, rx + ow / 2, ry + ow / 2, ang, outline)
    ca, sa = math.cos(ang), math.sin(ang)
    R = max(rx, ry) * SS
    for y in range(int(cy * SS - R), int(cy * SS + R) + 1):
        for x in range(int(cx * SS - R), int(cx * SS + R) + 1):
            dx, dy = x / SS - cx, y / SS - cy
            u, v = dx * ca + dy * sa, -dx * sa + dy * ca
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1:
                _set(x, y, c)


def draw():
    # ---- room ------------------------------------------------------------
    rect(0, 0, W, 828, WALL)
    rect(0, 828, W, H, FLOOR)
    rect(0, 812, W, 830, WALL2)
    ellipse(462, 918, 400, 82, RUG, INK, 8)
    ellipse(462, 918, 318, 60, RUG2)
    ellipse(462, 922, 262, 44, (84, 62, 52))          # soft shadow

    # ---- empty bowl stand (the evidence, right) --------------------------
    # pedestal
    polygon([(836, 690), (958, 690), (940, 892), (854, 892)], WOOD, INK, 8)
    polygon([(836, 690), (897, 690), (897, 892), (854, 892)], WOOD_D)
    ellipse(897, 690, 96, 26, WOOD, INK, 8)           # top
    ellipse(897, 688, 62, 16, WATER_D)                # wet ring where bowl sat
    ellipse(897, 688, 44, 11, WOOD)
    for dx, dy, r in [(830, 730, 9), (962, 744, 8)]:
        circle(dx, dy, r, WATER, INK, 5)              # drips sliding off

    # ---- cat body (sitting upright, statue-calm) -------------------------
    # tail curving up the left side, tip curling in
    tail = [(306, 902), (230, 898), (182, 856), (166, 792), (182, 732),
            (224, 698), (266, 700)]
    for p, q in zip(tail, tail[1:]):
        line(p[0], p[1], q[0], q[1], 46, INK)
    for p, q in zip(tail, tail[1:]):
        line(p[0], p[1], q[0], q[1], 31, GINGER)
    for x, y in [(196, 872), (172, 806), (194, 732)]:
        line(x - 13, y + 10, x + 13, y - 10, 11, GINGER_D)
    # neck, so the head visibly belongs to the body under the bowl rim
    polygon([(392, 596), (532, 596), (548, 712), (376, 712)], CREAM, INK, 9)
    # body
    ellipse(462, 782, 218, 168, CREAM, INK, 10)
    ellipse(462, 812, 118, 112, (253, 247, 232))      # chest
    # paired front legs: tapered columns, side outlines only (tops merge
    # into the chest), paws neatly together like a statue
    for cx in (412, 512):
        polygon([(cx - 33, 736), (cx + 33, 736), (cx + 41, 886),
                 (cx - 41, 886)], CREAM)
        line(cx - 33, 744, cx - 41, 880, 8, INK)
        line(cx + 33, 744, cx + 41, 880, 8, INK)
        ellipse(cx, 894, 54, 30, CREAM, INK, 9)       # paw
        for t in (-20, 0, 20):
            line(cx + t, 880, cx + t, 902, 5, INK)    # toe lines
    # haunches
    ellipse(300, 858, 78, 62, CREAM, INK, 9)
    ellipse(624, 858, 78, 62, CREAM, INK, 9)
    ellipse(292, 906, 52, 24, CREAM, INK, 8)
    ellipse(632, 906, 52, 24, CREAM, INK, 8)

    # ---- fishbowl helmet ---------------------------------------------------
    BCX, BCY, BR = 462, 372, 302
    circle(BCX, BCY, BR, WATER, INK, 12)              # water-filled sphere
    # air gap at the top of the bowl
    pts = []
    for s in range(41):
        a = math.pi + (math.pi) * s / 40              # upper arc, left->right
        pts.append((BCX + (BR - 8) * math.cos(a), BCY + (BR - 8) * math.sin(a)))
    # close the chord at y=196, dipping slightly
    pts += [(BCX + 210, 210), (BCX, 228), (BCX - 210, 210)]
    polygon(pts, GLASS)
    arc(BCX, BCY, BR - 4, BR - 4, math.pi, 2 * math.pi, 10, INK)
    # wavy waterline
    wave = [(BCX - 252 + i * 18, 206 + 9 * math.sin(i * 1.15)) for i in range(29)]
    for p, q in zip(wave, wave[1:]):
        line(p[0], p[1], q[0], q[1], 8, WATER_D)
    # deeper water band at the bottom of the sphere
    pts = []
    for s in range(41):
        a = (math.pi) * s / 40
        pts.append((BCX + (BR - 10) * math.cos(a), BCY + (BR - 10) * math.sin(a)))
    pts += [(BCX - 240, 560), (BCX, 532), (BCX + 240, 560)]
    polygon(pts, WATER_D)

    # ---- cat head inside the bowl -----------------------------------------
    # ears, tall and wide so both tips clear the fish
    polygon([(322, 380), (296, 204), (442, 288)], CREAM, INK, 10)
    polygon([(602, 380), (664, 196), (482, 288)], CREAM, INK, 10)
    polygon([(336, 348), (324, 246), (406, 302)], PINK)
    polygon([(592, 346), (630, 240), (518, 302)], PINK)
    # head
    ellipse(BCX, 452, 196, 172, CREAM, INK, 10)
    for x in (378, 410, 442):                         # forehead stripes
        line(x, 302, x, 340, 12, GINGER_D)
    # wide innocent eyes, pupils centered, looking straight at viewer
    for cx in (388, 536):
        ellipse(cx, 448, 42, 50, WHITE, INK, 8)
        circle(cx, 452, 19, INK)
        circle(cx - 7, 443, 7, WHITE)
    # brows raised, relaxed
    arc(388, 388, 44, 22, math.pi * 1.15, math.pi * 1.85, 9, INK)
    arc(536, 388, 44, 22, math.pi * 1.15, math.pi * 1.85, 9, INK)
    # nose + tiny closed-mouth smile
    polygon([(442, 512), (482, 512), (462, 534)], PINK, INK, 6)
    arc(442, 534, 22, 16, 0.15 * math.pi, 0.95 * math.pi, 7, INK)
    arc(482, 534, 22, 16, 0.05 * math.pi, 0.85 * math.pi, 7, INK)
    # blush
    ellipse(338, 522, 34, 18, PINK)
    ellipse(586, 522, 34, 18, PINK)
    # whiskers (underwater, unbothered)
    for sgn in (-1, 1):
        for dy, tilt in [(-16, -22), (2, 0), (20, 22)]:
            line(BCX + sgn * 92, 516 + dy, BCX + sgn * 196, 516 + dy + tilt,
                 6, INK)

    # ---- the fish: one huge orange giveaway, high in the bowl -------------
    FX, FY = 534, 292   # fully inside the water, tail clear of the glass
    polygon([(FX + 96, FY), (FX + 176, FY - 74), (FX + 158, FY),
             (FX + 176, FY + 74)], FISH_D, INK, 9)    # forked tail
    rot_ellipse(FX, FY, 118, 64, -0.10, FISH, INK, 10)
    polygon([(FX - 6, FY - 52), (FX + 44, FY - 96), (FX + 66, FY - 40)],
            FISH_D, INK, 8)                            # dorsal fin
    rot_ellipse(FX + 18, FY + 30, 40, 20, 0.7, FISH_D, INK, 7)  # side fin
    arc(FX - 52, FY, 34, 52, -1.15, 1.15, 8, FISH_D)  # gill curve
    circle(FX - 72, FY - 16, 17, WHITE, INK, 6)        # eye
    circle(FX - 74, FY - 16, 8, INK)
    arc(FX - 104, FY + 14, 16, 12, 0.2, 2.4, 6, INK)  # little o mouth

    # bubbles rising past the cat's ear
    for cx, cy, r in [(268, 300, 17), (238, 226, 13), (282, 168, 10),
                      (700, 392, 14), (728, 318, 10)]:
        circle(cx, cy, r, GLASS, WHITE, 6)

    # glass highlight + rim the head pokes through
    arc(BCX, BCY, BR - 34, BR - 34, math.pi * 1.08, math.pi * 1.42, 20, WHITE)
    # collar band following the sphere's curve (no plate, no teapot)
    arc(BCX, BCY, BR - 16, BR - 16, math.pi * 0.22, math.pi * 0.78, 30, GOLD)
    arc(BCX, BCY, BR - 2, BR - 2, math.pi * 0.22, math.pi * 0.78, 8, INK)
    arc(BCX, BCY, BR - 31, BR - 31, math.pi * 0.24, math.pi * 0.76, 7, INK)
    # drips falling from the rim
    for cx, cy in [(300, 716), (640, 730), (462, 712)]:
        polygon([(cx, cy - 26), (cx + 13, cy + 8), (cx - 13, cy + 8)],
                WATER, INK, 5)
        circle(cx, cy + 8, 13, WATER, INK, 5)


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            i = ((2 * y) * SW + 2 * x) * 3
            j = (y * W + x) * 3
            for k in range(3):
                out[j + k] = (buf[i + k] + buf[i + 3 + k] +
                              buf[i + SW * 3 + k] + buf[i + SW * 3 + 3 + k]) // 4
    return bytes(out)


def write_png(path, rgb):
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3] for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    rgb = downsample()
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
        size = write_png(path, rgb)
    except OSError:
        path = "entry.png"
        size = write_png(path, rgb)
    print(f"wrote {path} {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
