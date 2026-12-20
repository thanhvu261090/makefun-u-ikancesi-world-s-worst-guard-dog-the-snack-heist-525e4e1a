#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist.

A wordless picture drawn entirely in code with the Python standard
library only. A huge, dopey guard dog in a peaked cap proudly tips a
cookie jar into a tiny raccoon's loot sack on the kitchen counter,
tongue out, giving a thumbs-up, while the masked little thief sits in
the snacks looking thoroughly pleased with itself. No text anywhere.

Renders at 2048x2048, box-downsamples to 1024x1024, hand-encodes PNG.
"""
import math
import os
import struct
import zlib

S = 2048
OUT = 1024
buf = bytearray(S * S * 3)

INK = (58, 40, 34)
CREAM = (252, 240, 214)
WALL = (178, 216, 205)
WALL_D = (148, 193, 182)
FLOOR = (196, 141, 96)
FLOOR_D = (172, 118, 76)
COUNTER = (250, 225, 178)
CABINET = (94, 143, 138)
CABINET_D = (72, 117, 112)
NIGHT = (43, 58, 102)
MOON = (252, 232, 160)
DOG = (232, 168, 92)
DOG_L = (250, 216, 164)
DOG_D = (196, 122, 58)
EAR = (150, 86, 46)
PINK = (244, 140, 150)
TONGUE = (238, 110, 130)
CAP = (52, 84, 140)
CAP_D = (38, 62, 108)
GOLD = (250, 196, 64)
RED = (214, 74, 64)
GREY = (142, 150, 160)
GREY_L = (206, 212, 218)
GREY_D = (92, 100, 112)
MASK = (52, 56, 68)
COOKIE = (206, 144, 78)
CHOC = (96, 56, 36)
SACK = (164, 124, 78)
SACK_D = (132, 96, 56)
WHITE = (255, 252, 244)
GLASS = (196, 230, 238)


def _put(x, y, color, alpha=1.0):
    if 0 <= x < S and 0 <= y < S:
        i = (y * S + x) * 3
        if alpha >= 1.0:
            buf[i], buf[i + 1], buf[i + 2] = color
        else:
            inv = 1.0 - alpha
            buf[i] = int(buf[i] * inv + color[0] * alpha)
            buf[i + 1] = int(buf[i + 1] * inv + color[1] * alpha)
            buf[i + 2] = int(buf[i + 2] * inv + color[2] * alpha)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    x0, y0 = max(0, int(x0)), max(0, int(y0))
    x1, y1 = min(S, int(x1)), min(S, int(y1))
    if x1 <= x0 or y1 <= y0:
        return
    if alpha >= 1.0:
        row = bytes(color) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * S + x0) * 3
            buf[i:i + len(row)] = row
    else:
        for y in range(y0, y1):
            for x in range(x0, x1):
                _put(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, rot=0.0, alpha=1.0):
    ca, sa = math.cos(rot), math.sin(rot)
    ext = math.sqrt((rx * ca) ** 2 + (ry * sa) ** 2) + 2
    exty = math.sqrt((rx * sa) ** 2 + (ry * ca) ** 2) + 2
    for y in range(max(0, int(cy - exty)), min(S, int(cy + exty) + 1)):
        dy = y - cy
        for x in range(max(0, int(cx - ext)), min(S, int(cx + ext) + 1)):
            dx = x - cx
            u = (dx * ca + dy * sa) / rx
            v = (-dx * sa + dy * ca) / ry
            if u * u + v * v <= 1.0:
                _put(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, 0.0, alpha)


def capsule(x0, y0, x1, y1, w, color, alpha=1.0):
    r = w / 2.0
    minx, maxx = int(min(x0, x1) - r - 2), int(max(x0, x1) + r + 3)
    miny, maxy = int(min(y0, y1) - r - 2), int(max(y0, y1) + r + 3)
    dx, dy = x1 - x0, y1 - y0
    length2 = dx * dx + dy * dy or 1.0
    for y in range(max(0, miny), min(S, maxy)):
        for x in range(max(0, minx), min(S, maxx)):
            t = ((x - x0) * dx + (y - y0) * dy) / length2
            t = 0.0 if t < 0 else (1.0 if t > 1 else t)
            px, py = x0 + t * dx, y0 + t * dy
            if (x - px) ** 2 + (y - py) ** 2 <= r * r:
                _put(x, y, color, alpha)


def poly(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    y0, y1 = max(0, int(min(ys))), min(S - 1, int(max(ys)))
    n = len(points)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            ax, ay = points[i]
            bx, by = points[(i + 1) % n]
            if (ay <= y < by) or (by <= y < ay):
                xs.append(ax + (y - ay) * (bx - ax) / (by - ay))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            xa, xb = max(0, int(xs[i])), min(S - 1, int(xs[i + 1]))
            if alpha >= 1.0:
                row = bytes(color) * (xb - xa + 1)
                j = (y * S + xa) * 3
                buf[j:j + len(row)] = row
            else:
                for x in range(xa, xb + 1):
                    _put(x, y, color, alpha)


def arc(cx, cy, r, w, a0, a1, color, alpha=1.0):
    ext = r + w
    for y in range(max(0, int(cy - ext)), min(S, int(cy + ext) + 1)):
        for x in range(max(0, int(cx - ext)), min(S, int(cx + ext) + 1)):
            dx, dy = x - cx, y - cy
            d = math.sqrt(dx * dx + dy * dy)
            if abs(d - r) <= w / 2.0:
                a = math.atan2(dy, dx)
                while a < a0:
                    a += 2 * math.pi
                if a <= a1:
                    _put(x, y, color, alpha)


def oellipse(cx, cy, rx, ry, color, rot=0.0, grow=13):
    ellipse(cx, cy, rx + grow, ry + grow, INK, rot)
    ellipse(cx, cy, rx, ry, color, rot)


def ocapsule(x0, y0, x1, y1, w, color, grow=24):
    capsule(x0, y0, x1, y1, w + grow, INK)
    capsule(x0, y0, x1, y1, w, color)


def opoly(points, color, grow=13):
    cx = sum(p[0] for p in points) / len(points)
    cy = sum(p[1] for p in points) / len(points)
    big = []
    for x, y in points:
        dx, dy = x - cx, y - cy
        d = math.hypot(dx, dy) or 1.0
        big.append((x + dx / d * grow, y + dy / d * grow))
    poly(big, INK)
    poly(points, color)


def orect(x0, y0, x1, y1, color, grow=12):
    rect(x0 - grow, y0 - grow, x1 + grow, y1 + grow, INK)
    rect(x0, y0, x1, y1, color)


def star(cx, cy, r, color):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    opoly(pts, color, grow=8)


def heart(cx, cy, s, color):
    circle(cx - s * 0.42, cy - s * 0.25, s * 0.48, color)
    circle(cx + s * 0.42, cy - s * 0.25, s * 0.48, color)
    poly([(cx - s * 0.85, cy - s * 0.05), (cx + s * 0.85, cy - s * 0.05),
          (cx, cy + s * 0.95)], color)


def cookie(cx, cy, r, rot=0.0):
    oellipse(cx, cy, r, r * 0.92, COOKIE, rot, grow=9)
    for dx, dy in [(-0.4, -0.3), (0.25, -0.45), (0.45, 0.25),
                   (-0.15, 0.4), (0.05, 0.0)]:
        ca, sa = math.cos(rot), math.sin(rot)
        circle(cx + (dx * ca - dy * sa) * r, cy + (dx * sa + dy * ca) * r,
               r * 0.16, CHOC)


def sparkle(cx, cy, r, color=GOLD):
    poly([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
          (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
          (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
          (cx - r * 0.28, cy - r * 0.28)], color)


# ---------------------------------------------------------------- scene
def draw():
    # wall, tiles, floor
    rect(0, 0, S, 1760, WALL)
    for x in range(0, S, 256):
        rect(x, 0, x + 6, 1250, WALL_D, alpha=0.55)
    for y in range(0, 1250, 256):
        rect(0, y, S, y + 6, WALL_D, alpha=0.55)
    rect(0, 1760, S, S, FLOOR)
    for x in range(-200, S, 340):
        poly([(x, S), (x + 180, 1760), (x + 186, 1760), (x + 30, S)], FLOOR_D)
    rect(0, 1752, S, 1770, INK)

    # open night window, top right (where the intruder came in)
    orect(1450, 110, 1930, 620, NIGHT, grow=16)
    rect(1450, 110, 1930, 620, NIGHT)
    circle(1800, 250, 78, MOON)
    circle(1762, 228, 66, NIGHT)
    for sx, sy, sr in [(1530, 200, 12), (1620, 330, 9), (1560, 470, 10),
                       (1700, 520, 8), (1870, 430, 10)]:
        sparkle(sx, sy, sr * 2.2, WHITE)
    rect(1678, 110, 1702, 620, CREAM)
    rect(1450, 352, 1930, 376, CREAM)
    rect(1420, 620, 1960, 662, CREAM)
    rect(1420, 620, 1960, 634, INK)
    # little muddy paw prints trailing from the window to the counter
    for px, py, pr in [(1500, 730, 26), (1585, 815, 26), (1495, 905, 26)]:
        ellipse(px, py, pr, pr * 1.25, INK, alpha=0.35)
        for ox in (-34, 0, 34):
            circle(px + ox, py - 42, 13, INK, alpha=0.35)

    # hanging pans / shelf top left, kept simple
    rect(90, 300, 560, 330, SACK_D)
    rect(90, 300, 560, 312, INK)
    for jx, jc in [(180, RED), (300, GOLD), (420, CABINET)]:
        orect(jx - 52, 168, jx + 52, 300, GLASS, grow=9)
        rect(jx - 52, 222, jx + 52, 300, jc)
        rect(jx - 60, 146, jx + 60, 172, SACK_D)

    # kitchen counter + cabinets (right two thirds)
    rect(760, 1252, S, 1330, COUNTER)
    rect(760, 1252, S, 1272, INK)
    rect(760, 1312, S, 1330, INK)
    rect(790, 1330, S, 1760, CABINET)
    for dx in (820, 1180, 1540):
        rect(dx, 1380, dx + 320, 1700, CABINET_D)
        rect(dx + 18, 1398, dx + 302, 1682, CABINET)
        circle(dx + 292, 1540, 17, GOLD)
    rect(790, 1330, 806, 1760, INK)

    # (counter kept clear so the jar, sack and thief read at a glance)

    # ---------------------------------------------------------- the dog
    # wagging tail with motion arcs, far left
    arc(300, 1420, 250, 26, math.radians(150), math.radians(235), INK, alpha=0.4)
    arc(300, 1420, 330, 26, math.radians(155), math.radians(230), INK, alpha=0.25)
    ocapsule(430, 1520, 215, 1330, 105, DOG)
    oellipse(205, 1315, 62, 62, DOG_L, grow=10)

    # hind legs + big feet on the floor
    ocapsule(520, 1580, 500, 1870, 165, DOG)
    ocapsule(830, 1580, 870, 1870, 165, DOG)
    oellipse(478, 1912, 150, 62, DOG_L, grow=12)
    oellipse(905, 1912, 150, 62, DOG_L, grow=12)
    for fx in (430, 500, 858, 928):
        capsule(fx, 1882, fx, 1928, 13, INK)

    # body
    oellipse(680, 1330, 360, 430, DOG, grow=15)
    oellipse(690, 1420, 235, 320, DOG_L, grow=0)
    ellipse(690, 1420, 235, 320, DOG_L)
    # spot on the hip
    ellipse(430, 1200, 105, 150, DOG_D, rot=0.4)

    # left arm: huge thumbs-up to the viewer
    ocapsule(400, 1180, 225, 1055, 150, DOG)
    oellipse(208, 1005, 105, 118, DOG_L, grow=12)
    ocapsule(272, 952, 300, 788, 82, DOG_L)          # thumb up
    for i, fx in enumerate((150, 208, 262)):
        capsule(fx, 1068, fx + 6, 1122, 14, INK)    # curled fingers

    # right arm reaching out, holding the cookie jar tilted over the sack
    ocapsule(960, 1120, 1215, 900, 145, DOG)

    # head
    oellipse(400, 640, 105, 265, EAR, rot=0.28, grow=13)    # left ear
    oellipse(965, 620, 100, 250, EAR, rot=-0.35, grow=13)   # right ear
    oellipse(680, 640, 330, 300, DOG, grow=15)
    ellipse(845, 520, 120, 105, DOG_D, rot=-0.4)            # eye spot
    # muzzle
    oellipse(700, 800, 205, 140, DOG_L, grow=11)
    oellipse(705, 738, 82, 58, INK, grow=0)
    ellipse(672, 718, 26, 16, WHITE, rot=-0.4)
    # enormous dopey grin + tongue lolling out
    arc(700, 790, 150, 26, math.radians(18), math.radians(162), INK)
    opoly([(648, 918), (772, 918), (758, 1068), (700, 1102), (656, 1062)],
          TONGUE, grow=10)
    capsule(708, 950, 706, 1058, 13, (204, 78, 98))
    # one proud tooth
    opoly([(560, 892), (612, 892), (586, 958)], WHITE, grow=7)
    # eyes: squeezed shut with pride, brows high
    arc(545, 668, 62, 24, math.radians(195), math.radians(345), INK)
    arc(845, 648, 62, 24, math.radians(195), math.radians(345), INK)
    arc(545, 592, 70, 20, math.radians(205), math.radians(335), INK)
    arc(845, 572, 70, 20, math.radians(205), math.radians(335), INK)
    # rosy cheeks
    ellipse(468, 760, 62, 40, PINK, alpha=0.75)
    ellipse(930, 740, 62, 40, PINK, alpha=0.75)

    # guard cap with a gold star, worn at a jaunty angle
    opoly([(392, 470), (430, 300), (560, 205), (800, 195), (935, 290),
           (968, 455), (800, 520), (560, 528)], CAP, grow=13)
    opoly([(392, 470), (968, 455), (1015, 545), (760, 600), (470, 585),
           (360, 540)], CAP_D, grow=11)                     # peak
    star(682, 352, 72, GOLD)
    circle(682, 205, 30, GOLD)
    # collar + star tag
    arc(680, 905, 265, 62, math.radians(25), math.radians(155), RED)
    star(680, 1152, 56, GOLD)

    # hearts of pure helpfulness around the dog
    heart(215, 470, 62, PINK)
    heart(1090, 400, 48, PINK)
    heart(150, 760, 42, RED)

    # ---------------------------------------------- cookie jar, tipped
    # glass jar held at a pour angle above the sack
    jar = [(1135, 640), (1335, 735), (1245, 985), (1050, 890)]
    opoly(jar, GLASS, grow=12)
    # cookies still inside the jar
    cookie(1150, 800, 58, 0.4)
    cookie(1232, 862, 52, -0.3)
    cookie(1118, 905, 48, 0.9)
    # jar rim at the pouring mouth + lid dangling from dog's paw
    ocapsule(1135, 640, 1335, 735, 46, RED)
    ocapsule(1218, 905, 1288, 905, 120, DOG_L)   # paw gripping jar base
    # stream of cookies arcing from jar mouth into the sack
    for cx, cy, r, rot in [(1365, 790, 46, 0.3), (1412, 875, 50, -0.5),
                           (1428, 972, 46, 0.8), (1418, 1062, 42, 0.1)]:
        cookie(cx, cy, r, rot)
    sparkle(1330, 700, 44)
    sparkle(1505, 905, 36)

    # ------------------------------------------------------- the raccoon
    # striped tail curling up behind, on the counter
    ocapsule(1765, 1180, 1885, 985, 118, GREY)
    for tx, ty in [(1818, 1095), (1852, 1018)]:
        capsule(tx - 52, ty + 30, tx + 52, ty - 30, 40, MASK)
    oellipse(1892, 962, 66, 66, GREY_L, grow=10)
    # body sitting in the snacks
    oellipse(1620, 1115, 165, 150, GREY, grow=13)
    oellipse(1620, 1150, 105, 105, GREY_L, grow=0)
    ellipse(1620, 1150, 105, 105, GREY_L)
    # feet kicked out, utterly relaxed
    oellipse(1492, 1240, 72, 38, GREY_D, rot=0.25, grow=9)
    oellipse(1752, 1240, 72, 38, GREY_D, rot=-0.25, grow=9)
    # ears
    opoly([(1508, 858), (1492, 742), (1592, 800)], GREY, grow=10)
    opoly([(1732, 858), (1752, 742), (1650, 800)], GREY, grow=10)
    poly([(1518, 832), (1512, 772), (1562, 804)], PINK)
    poly([(1722, 832), (1732, 772), (1680, 804)], PINK)
    # head
    oellipse(1620, 905, 168, 148, GREY, grow=13)
    # bandit mask
    oellipse(1620, 885, 158, 72, MASK, grow=0)
    ellipse(1620, 885, 158, 72, MASK)
    # smug half-lidded eyes, glancing at the viewer
    oellipse(1558, 888, 40, 34, WHITE, grow=6)
    oellipse(1684, 888, 40, 34, WHITE, grow=6)
    circle(1568, 896, 16, INK)
    circle(1694, 896, 16, INK)
    rect(1508, 842, 1610, 876, MASK)
    rect(1634, 842, 1736, 876, MASK)
    capsule(1514, 878, 1604, 878, 13, INK)
    capsule(1640, 878, 1730, 878, 13, INK)
    # muzzle, tiny nose, self-satisfied smirk with a cookie crumb
    oellipse(1620, 985, 92, 66, GREY_L, grow=9)
    oellipse(1620, 952, 34, 24, INK, grow=0)
    arc(1632, 985, 52, 16, math.radians(15), math.radians(130), INK)
    cookie(1708, 1018, 40, 0.5)
    ellipse(1492, 962, 40, 27, PINK, alpha=0.8)
    ellipse(1750, 962, 40, 27, PINK, alpha=0.8)
    # one paw patting its full belly, other waving the dog on for more
    ocapsule(1510, 1090, 1585, 1175, 72, GREY)
    oellipse(1598, 1188, 46, 40, GREY_D, grow=8)
    ocapsule(1725, 1065, 1818, 955, 68, GREY)
    oellipse(1832, 938, 48, 48, GREY_D, grow=8)
    for ox, oy in [(-34, -52), (0, -66), (36, -50)]:
        ocapsule(1832, 930, 1832 + ox, 930 + oy, 26, GREY_D, grow=14)
    # motion ticks by the waving paw: "keep it coming"
    for a in (math.radians(-70), math.radians(-35), math.radians(0)):
        x0 = 1905 + 60 * math.cos(a)
        y0 = 905 + 60 * math.sin(a)
        capsule(x0, y0, x0 + 52 * math.cos(a), y0 + 52 * math.sin(a), 15, INK)

    # loot sack on the counter, overflowing (drawn last, in front)
    opoly([(1292, 1252), (1312, 1095), (1372, 1032), (1478, 1032),
           (1538, 1095), (1558, 1252)], SACK, grow=13)
    ellipse(1425, 1165, 88, 78, SACK_D, alpha=0.55)
    ocapsule(1352, 1048, 1498, 1048, 44, SACK_D)      # tied neck
    cookie(1372, 1012, 52, 0.2)
    cookie(1468, 1002, 48, -0.6)
    cookie(1422, 962, 44, 0.9)
    # a sandwich poking out of the sack
    opoly([(1330, 1035), (1425, 945), (1448, 1035)], CREAM, grow=8)
    poly([(1348, 1018), (1422, 955), (1432, 1018)], (120, 190, 110))
    # patch on the sack
    orect(1368, 1148, 1468, 1232, RED, grow=8)
    for px in range(1382, 1462, 22):
        capsule(px, 1158, px, 1178, 8, WHITE)
        capsule(px, 1202, px, 1222, 8, WHITE)

    # crumbs scattered across the counter and floor
    for cx, cy, r in [(1085, 1228, 17), (1180, 1240, 13), (1605, 1236, 15),
                      (980, 1905, 16), (1120, 1960, 13), (330, 1975, 14)]:
        circle(cx, cy, r, COOKIE)
        circle(cx - r // 3, cy - r // 4, max(4, r // 4), CHOC)
    sparkle(1010, 560, 40)
    sparkle(320, 250, 34)


def encode_png(width, height, rows):
    raw = b"".join(b"\x00" + row for row in rows)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    draw()
    rows = []
    for y in range(OUT):
        row = bytearray()
        for x in range(OUT):
            r = g = b = 0
            for dy in (0, 1):
                base = ((2 * y + dy) * S + 2 * x) * 3
                r += buf[base] + buf[base + 3]
                g += buf[base + 1] + buf[base + 4]
                b += buf[base + 2] + buf[base + 5]
            row += bytes((r // 4, g // 4, b // 4))
        rows.append(bytes(row))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(encode_png(OUT, OUT, rows))
    print(path)


if __name__ == "__main__":
    main()
