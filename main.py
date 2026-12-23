"""make.fun entry u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8.
Pure-stdlib renderer for python3.13 (no third-party packages): a small software
rasterizer draws the corgi astronaut ramen scene onto an RGB bytearray and a
built-in PNG encoder writes a deterministic 1024x1024 entry.png to
$MAKEFUN_OUTPUT_DIR. No network, no fonts, no external files, seeded randomness.
"""
import binascii
import math
import os
import random
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)

WALL, WALL_D = bytes((30, 34, 60)), bytes((24, 27, 48))
STAR, SPARK, SEA, ATMO = bytes((240, 244, 255)), bytes((255, 242, 190)), bytes((56, 124, 204)), bytes((152, 204, 248))
LAND, LAND2, CLOUD = bytes((86, 176, 96)), bytes((64, 148, 78)), bytes((242, 248, 254))
METAL, METAL_L, METAL_D = bytes((152, 160, 176)), bytes((198, 206, 220)), bytes((106, 114, 132))
SUIT, PANEL, PACK = bytes((246, 247, 250)), bytes((224, 228, 238)), bytes((204, 208, 220))
ORANGE, FUR, INNER = bytes((242, 132, 44)), bytes((236, 152, 64)), bytes((244, 150, 150))
WHITE, EYE, BROWN = bytes((252, 252, 254)), bytes((38, 34, 44)), bytes((120, 80, 42))
NOSE, MOUTH, TONGUE, TONGUE_D = bytes((70, 34, 38)), bytes((72, 30, 36)), bytes((240, 112, 134)), bytes((212, 82, 108))
DOME, RIM, CUP, CUP_SH, RED = bytes((172, 218, 246)), bytes((250, 252, 255)), bytes((248, 246, 240)), bytes((226, 222, 212)), bytes((208, 52, 52))
NOODLE, BROTH, CHOP = bytes((240, 202, 96)), bytes((244, 164, 64)), bytes((184, 132, 76))

PCX, PCY, PR = 560, 320, 236  # porthole centre and window radius


def hline(xa, xb, y, c):
    if y < 0 or y >= H or xa > xb:
        return
    xa, xb = max(0, xa), min(W - 1, xb)
    i = (y * W + xa) * 3
    n = (xb - xa + 1) * 3
    buf[i:i + n] = c * (n // 3)


def fill_rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H - 1, y1) + 1):
        hline(x0, x1, y, c)


def fill_ellipse(cx, cy, rx, ry, c):
    if rx <= 0 or ry <= 0:
        return
    for y in range(max(0, int(cy - ry)), min(H - 1, int(cy + ry)) + 1):
        t = (y - cy) / ry
        dx = rx * math.sqrt(max(0.0, 1.0 - t * t))
        hline(int(cx - dx), int(cx + dx), y, c)


def fill_circle(cx, cy, r, c): fill_ellipse(cx, cy, r, r, c)


def fill_ring(cx, cy, ro, ri, c):
    for y in range(max(0, int(cy - ro)), min(H - 1, int(cy + ro)) + 1):
        t = y - cy
        d2 = ro * ro - t * t
        if d2 <= 0:
            continue
        dxo = math.sqrt(d2)
        i2 = ri * ri - t * t
        if i2 <= 0:
            hline(int(cx - dxo), int(cx + dxo), y, c)
        else:
            dxi = math.sqrt(i2)
            hline(int(cx - dxo), int(cx - dxi), y, c)
            hline(int(cx + dxi), int(cx + dxo), y, c)


def fill_polygon(pts, c):
    ys = [p[1] for p in pts]
    n = len(pts)
    for y in range(max(0, int(min(ys))), min(H - 1, int(max(ys))) + 1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            ax, ay = pts[i]
            bx, by = pts[(i + 1) % n]
            if (ay <= yc) != (by <= yc):
                xs.append(ax + (yc - ay) * (bx - ax) / (by - ay))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            hline(int(xs[i]), int(xs[i + 1]), y, c)


def draw_line(x0, y0, x1, y1, c, w=4):
    steps = max(2, int(2 * math.hypot(x1 - x0, y1 - y0)))
    for i in range(steps + 1):
        t = i / steps
        fill_circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2.0, c)


def sparkle(x, y, r, c):
    k = 0.28 * r
    fill_polygon([(x, y - r), (x + k, y - k), (x + r, y), (x + k, y + k),
                  (x, y + r), (x - k, y + k), (x - r, y), (x - k, y - k)], c)


def scene():
    random.seed(7)
    fill_rect(0, 0, W - 1, H - 1, WALL)                   # dark navy cabin wall
    fill_rect(96, 0, 102, H - 1, WALL_D)
    fill_rect(922, 0, 928, H - 1, WALL_D)
    fill_rect(0, 950, W - 1, 956, WALL_D)
    # deep space seen through the porthole
    for _ in range(90):
        x, y = PCX + random.uniform(-228, 228), PCY + random.uniform(-228, 228)
        if (x - PCX) ** 2 + (y - PCY) ** 2 < 228 ** 2:
            fill_circle(x, y, random.choice((1.2, 1.6, 2.2, 3.0)), STAR)
    sparkle(430, 168, 13, STAR)
    sparkle(468, 126, 8, STAR)
    fill_circle(655, 425, 155, SEA)                       # Earth
    fill_ring(655, 425, 163, 155, ATMO)                   # light-blue atmosphere rim
    fill_ellipse(598, 372, 56, 40, LAND)
    fill_ellipse(706, 468, 58, 42, LAND2)
    fill_ellipse(740, 350, 38, 28, LAND)
    fill_ellipse(566, 490, 42, 32, LAND2)
    fill_ellipse(588, 330, 42, 13, CLOUD)
    fill_ellipse(622, 320, 30, 11, CLOUD)
    fill_ellipse(678, 502, 46, 14, CLOUD)
    fill_ellipse(560, 434, 34, 11, CLOUD)
    # wall back over everything outside the window, then metal frame + rivets
    fill_ring(PCX, PCY, 900, PR, WALL)
    fill_ring(PCX, PCY, 268, PR, METAL)
    fill_ring(PCX, PCY, 268, 261, METAL_L)
    fill_ring(PCX, PCY, 244, PR, METAL_D)
    for i in range(12):
        a = i * math.pi / 6
        rx, ry = PCX + 252 * math.cos(a), PCY + 252 * math.sin(a)
        fill_circle(rx, ry, 9, METAL_D)
        fill_circle(rx - 3, ry - 3, 3, METAL_L)
    # corgi astronaut, centre-left, in zero gravity
    fill_ellipse(240, 810, 84, 128, PACK)                 # backpack
    fill_ellipse(420, 830, 186, 132, SUIT)                # torso
    fill_ellipse(420, 706, 98, 26, ORANGE)                # collar trim
    fill_ellipse(420, 704, 64, 13, SUIT)
    fill_rect(340, 742, 500, 822, PANEL)                  # chest panel
    for x, col in ((354, RED), (388, SPARK), (422, LAND), (456, SEA)):
        fill_rect(x, 768, x + 22, 790, col)
    draw_line(300, 724, 252, 696, SUIT, 44)               # left arm
    fill_circle(244, 686, 30, ORANGE)                     # left glove
    draw_line(544, 730, 660, 528, SUIT, 44)               # right arm reaching up
    fill_circle(662, 518, 30, ORANGE)                     # right glove
    draw_line(372, 934, 330, 982, SUIT, 40)               # legs
    draw_line(468, 934, 512, 976, SUIT, 40)
    fill_ellipse(322, 996, 46, 26, ORANGE)                # boots
    fill_ellipse(524, 988, 46, 26, ORANGE)
    fill_ellipse(322, 980, 30, 12, SUIT)
    fill_ellipse(524, 972, 30, 12, SUIT)
    fill_polygon([(306, 442), (330, 306), (408, 388)], FUR)    # big upright ears
    fill_polygon([(494, 442), (470, 306), (392, 388)], FUR)
    fill_polygon([(322, 416), (338, 330), (390, 392)], INNER)
    fill_polygon([(478, 416), (462, 330), (410, 392)], INNER)
    fill_circle(400, 520, 150, FUR)                       # head
    fill_polygon([(382, 384), (418, 384), (438, 560), (362, 560)], WHITE)  # blaze
    fill_ellipse(400, 585, 100, 82, WHITE)                # muzzle
    fill_circle(348, 502, 21, EYE)                        # big eyes + sparkles
    fill_circle(452, 502, 21, EYE)
    fill_circle(341, 495, 7, WHITE)
    fill_circle(445, 495, 7, WHITE)
    fill_circle(356, 510, 3, WHITE)
    fill_circle(460, 510, 3, WHITE)
    draw_line(316, 458, 366, 446, BROWN, 11)              # raised brows
    draw_line(484, 458, 434, 446, BROWN, 11)
    fill_ellipse(400, 560, 17, 13, NOSE)
    fill_ellipse(400, 620, 66, 30, MOUTH)                 # wide open smile
    fill_ellipse(424, 668, 24, 38, TONGUE)                # lolling tongue
    draw_line(424, 640, 424, 696, TONGUE_D, 4)
    fill_ring(400, 500, 233, 225, RIM)                    # helmet white rim
    fill_ring(400, 500, 225, 219, DOME)                   # light-blue glass edge
    draw_line(258, 402, 322, 320, WHITE, 12)              # glare streak
    draw_line(238, 452, 264, 418, WHITE, 8)
    # tilted instant-ramen cup, top-right
    fill_polygon([(758, 162), (898, 130), (868, 302), (742, 286)], CUP)
    fill_polygon([(766, 208), (892, 182), (898, 226), (772, 252)], RED)
    fill_ellipse(828, 146, 72, 17, CUP_SH)
    fill_ellipse(828, 144, 58, 12, BROTH)
    pts = ((800, 150), (742, 240), (706, 330), (660, 420), (612, 500),
           (552, 556), (486, 604), (430, 645))            # one long noodle
    for a, b in zip(pts, pts[1:]):
        draw_line(a[0], a[1], b[0], b[1], NOODLE, 9)
    draw_line(670, 502, 770, 320, CHOP, 7)                # chopsticks toward cup
    draw_line(684, 526, 788, 336, CHOP, 7)
    for x, y, r in ((640, 428, 9), (700, 542, 7), (744, 380, 6),
                    (620, 178, 6), (588, 664, 7)):        # broth droplets
        fill_circle(x, y, r, BROTH)
    for x, y, r in ((170, 190, 16), (900, 690, 13), (934, 408, 11),
                    (120, 620, 10), (946, 150, 12)):      # sparkle stars
        sparkle(x, y, r, SPARK)


def write_png(path):
    stride = W * 3
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)   # 8-bit RGB
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


if __name__ == "__main__":
    scene()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    write_png(out_path)
    print("wrote", out_path)
