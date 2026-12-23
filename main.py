"""make.fun entry — u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8

Deterministic Pillow renderer, authored from the entry spec (no external art):
a cheerful corgi astronaut floats in zero gravity beside a round porthole
window overlooking Earth, slurping ONE long noodle that stretches from a
tilted floating instant-ramen cup all the way to its tongue. Chopsticks in
one glove reach up toward the cup; extra noodles and broth droplets drift
away as zero-g spheres among sparkle stars and tiny bubbles.

Output: <MAKEFUN_OUTPUT_DIR|/output>/entry.png — 1024x1024 PNG, flat vector
style on a dark navy cabin wall with subtle panel lines, rendered at
2048x2048 and downscaled with LANCZOS for smooth edges.

Run: MAKEFUN_OUTPUT_DIR=/output python3 main.py
"""

import math
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

S = 2            # supersample factor: draw at 2048, save at 1024
SIZE = 1024
DEV = SIZE * S

try:
    RESAMPLE = Image.Resampling.BICUBIC
    LANCZOS = Image.Resampling.LANCZOS
except AttributeError:  # very old Pillow
    RESAMPLE = Image.BICUBIC
    LANCZOS = Image.LANCZOS

# ------------------------------------------------------------------ palette
WALL = (29, 43, 80)         # dark navy cabin wall
PANEL = (40, 58, 106)       # subtle panel seams
RIVET2 = (48, 68, 118)
SPACE = (9, 15, 43)
OUT = (51, 35, 26)          # cartoon outline

ORANGE = (242, 145, 61)
ORANGE_D = (214, 118, 38)
MUZZLE = (247, 170, 95)
BLUSH = (238, 116, 66)
CREAM = (255, 255, 255)
SUIT = (243, 246, 251)
GREY = (154, 165, 184)
GREY_D = (118, 129, 150)
PACK = (141, 153, 175)
PACK_D = (110, 121, 143)
RED = (226, 70, 62)
GREEN = (94, 196, 112)
YELLOW = (243, 203, 82)
BLUE = (86, 162, 231)
BROW = (124, 62, 20)
EYE = (40, 24, 16)
NOSE = (66, 32, 20)
MOUTH = (84, 38, 26)
TONGUE = (255, 143, 163)
TONGUE_D = (219, 96, 124)
NOODLE = (243, 217, 122)
NOODLE_D = (206, 170, 74)
BROTH = (233, 179, 94)
BROTH_D = (210, 152, 66)
CHOP = (219, 162, 92)
FRAME = (176, 187, 206)
FRAME_D = (126, 138, 160)
FRAME_L = (235, 241, 249)
RIVET = (128, 140, 162)
OCEAN = (52, 130, 218)
LAND = (94, 182, 108)
LAND_D = (72, 156, 90)
ATMO = (162, 216, 255)
SPARK = (255, 243, 176)
STAR_SHADES = [(255, 255, 255), (203, 217, 255), (255, 240, 198)]
BUBBLE = (214, 231, 255)

# porthole / earth geometry (1024-space units)
GX, GY, GR_OUT, GR = 640.0, 320.0, 250.0, 212.0
EX, EY, ER = 715.0, 455.0, 160.0


# ------------------------------------------------------------------ helpers
def P(x, y):
    return (x * S, y * S)


def B(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def U(w):
    return max(1, round(w * S))


def poly(d, pts, fill=None, outline=None, ow=0):
    spts = [P(x, y) for (x, y) in pts]
    if fill is not None:
        d.polygon(spts, fill=fill)
    if outline is not None:
        d.line(spts + [spts[0]], fill=outline, width=U(ow), joint="curve")


def ell(d, x0, y0, x1, y1, fill=None, outline=None, ow=0):
    d.ellipse(B(x0, y0, x1, y1), fill=fill, outline=outline,
              width=U(ow) if outline else 0)


def rrect(d, x0, y0, x1, y1, r, fill=None, outline=None, ow=0):
    d.rounded_rectangle(B(x0, y0, x1, y1), radius=r * S, fill=fill,
                        outline=outline, width=U(ow) if outline else 0)


def stroke(d, pts, w, fill):
    d.line([P(x, y) for (x, y) in pts], fill=fill, width=U(w), joint="curve")


def outlined_stroke(d, pts, w, fill, ow):
    stroke(d, pts, w + 2 * ow, OUT)
    stroke(d, pts, w, fill)


def sparkle(d, cx, cy, r, fill, rot=0.0):
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i + rot
        rad = r if i % 2 == 0 else r * 0.38
        pts.append(P(cx + rad * math.sin(ang), cy - rad * math.cos(ang)))
    d.polygon(pts, fill=fill)


def bubble(d, cx, cy, r):
    ell(d, cx - r, cy - r, cx + r, cy + r, fill=BUBBLE,
        outline=(255, 255, 255), ow=2)
    ell(d, cx - r * 0.45, cy - r * 0.55, cx - r * 0.05, cy - r * 0.15,
        fill=(255, 255, 255))


def droplet(d, cx, cy, r):
    ell(d, cx - r, cy - r, cx + r, cy + r, fill=BROTH, outline=BROTH_D, ow=2)
    ell(d, cx - r * 0.45, cy - r * 0.55, cx - r * 0.05, cy - r * 0.15,
        fill=(255, 244, 220))


def catmull(pts, segs=24):
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for j in range(segs):
            t = j / segs
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t
                       + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t
                       + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(pts[-1])
    return out


# ------------------------------------------------------------------- scenes
def draw_wall(d):
    d.line([P(-20, 120), P(1044, 120)], fill=PANEL, width=U(3))
    d.line([P(-20, 700), P(1044, 700)], fill=PANEL, width=U(3))
    d.line([P(90, -20), P(90, 1044)], fill=PANEL, width=U(3))
    d.line([P(935, -20), P(935, 1044)], fill=PANEL, width=U(3))
    for (rx, ry) in ((90, 120), (512, 120), (935, 120),
                     (90, 700), (512, 700), (935, 700)):
        ell(d, rx - 4, ry - 4, rx + 4, ry + 4, fill=RIVET2)


def draw_porthole(img):
    glass = Image.new("RGBA", (DEV, DEV), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glass)
    ell(gd, GX - GR, GY - GR, GX + GR, GY + GR, fill=SPACE)

    rng = random.Random(20261223)  # fixed seed -> deterministic starfield
    for _ in range(70):
        a = rng.uniform(0, 2 * math.pi)
        rr = math.sqrt(rng.uniform(0, 1)) * (GR - 14)
        sx, sy = GX + rr * math.cos(a), GY + rr * math.sin(a)
        r = rng.uniform(1.3, 3.2)
        ell(gd, sx - r, sy - r, sx + r, sy + r, fill=rng.choice(STAR_SHADES))
    for (sx, sy, r) in ((505, 190, 7), (568, 122, 5), (520, 300, 6),
                        (585, 415, 6), (700, 172, 6)):
        sparkle(gd, sx, sy, r, (255, 255, 255))

    earth = Image.new("RGBA", (DEV, DEV), (0, 0, 0, 0))
    ed = ImageDraw.Draw(earth)
    ell(ed, EX - ER - 11, EY - ER - 11, EX + ER + 11, EY + ER + 11, fill=ATMO)
    ell(ed, EX - ER, EY - ER, EX + ER, EY + ER, fill=OCEAN)
    ell(ed, 645, 340, 805, 455, fill=LAND)
    ell(ed, 580, 465, 715, 585, fill=LAND)
    ell(ed, 760, 490, 885, 600, fill=LAND)
    ell(ed, 695, 555, 795, 640, fill=LAND_D)
    ell(ed, 615, 375, 700, 445, fill=LAND_D)
    ell(ed, 795, 375, 875, 452, fill=LAND_D)
    emask = Image.new("L", (DEV, DEV), 0)
    ImageDraw.Draw(emask).ellipse(
        B(EX - ER - 11, EY - ER - 11, EX + ER + 11, EY + ER + 11), fill=255)
    earth.putalpha(ImageChops.multiply(earth.split()[3], emask))

    cloud = Image.new("RGBA", (DEV, DEV), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cloud)

    def puff(cx, cy, s):
        ell(cd, cx - s, cy - s * 0.55, cx + s, cy + s * 0.55,
            fill=(255, 255, 255, 235))
        ell(cd, cx - s * 0.55, cy - s * 0.92, cx + s * 0.72, cy + s * 0.12,
            fill=(255, 255, 255, 235))
        ell(cd, cx - s * 0.8, cy - s * 0.12, cx + s * 0.5, cy + s * 0.75,
            fill=(255, 255, 255, 235))

    puff(660, 395, 52)
    puff(800, 430, 44)
    puff(705, 545, 48)
    puff(835, 555, 36)
    puff(600, 470, 30)
    cloud = cloud.filter(ImageFilter.GaussianBlur(12))
    cmask = ImageChops.darker(cloud.split()[3], emask)
    earth.paste(cloud, (0, 0), cmask)

    glass.paste(earth, (0, 0), earth.split()[3])

    gmask = Image.new("L", (DEV, DEV), 0)
    ImageDraw.Draw(gmask).ellipse(B(GX - GR, GY - GR, GX + GR, GY + GR),
                                  fill=255)
    img.paste(glass, (0, 0), gmask)

    d = ImageDraw.Draw(img)
    ell(d, GX - GR_OUT, GY - GR_OUT, GX + GR_OUT, GY + GR_OUT,
        fill=FRAME, outline=OUT, ow=4)
    ell(d, GX - GR, GY - GR, GX + GR, GY + GR, outline=FRAME_D, ow=5)
    for i in range(10):
        a = math.radians(8 + i * 36)
        rx = GX + (GR_OUT - 19) * math.cos(a)
        ry = GY + (GR_OUT - 19) * math.sin(a)
        ell(d, rx - 7, ry - 7, rx + 7, ry + 7, fill=RIVET,
            outline=FRAME_D, ow=2)
        ell(d, rx - 4.5, ry - 4.5, rx - 1.2, ry - 1.2, fill=FRAME_L)

    ov = Image.new("RGBA", (DEV, DEV), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.arc(B(GX - GR + 5, GY - GR + 5, GX + GR - 5, GY + GR - 5),
           195, 252, fill=(255, 255, 255, 150), width=U(8))
    od.arc(B(GX - GR + 9, GY - GR + 9, GX + GR - 9, GY + GR - 9),
           15, 62, fill=(255, 255, 255, 110), width=U(8))
    od.arc(B(GX - GR_OUT + 6, GY - GR_OUT + 6, GX + GR_OUT - 6, GY + GR_OUT - 6),
           200, 250, fill=(255, 255, 255, 170), width=U(10))
    od.arc(B(GX - GR_OUT + 6, GY - GR_OUT + 6, GX + GR_OUT - 6, GY + GR_OUT - 6),
           20, 70, fill=(15, 25, 50, 90), width=U(9))
    return Image.alpha_composite(img, ov)


def make_cup():
    cw, ch = 128, 190
    spr = Image.new("RGBA", (cw * S, ch * S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(spr)

    sil = [(12, 40), (108, 40), (99, 145)]
    for a in range(0, 181, 8):
        ang = math.radians(a)
        sil.append((60 + 39 * math.cos(ang), 145 + 27 * math.sin(ang)))
    poly(sd, sil, fill=CREAM)
    poly(sd, [(13.5, 44), (29, 44), (36, 166), (25, 166)],
         fill=(226, 233, 242))
    poly(sd, [(15.5, 78), (104.5, 78), (101, 118), (19, 118)], fill=RED)
    rrect(sd, 44, 88, 76, 110, 5, fill=CREAM)
    sd.line([P(50, 96), P(70, 96)], fill=RED, width=U(3))
    sd.line([P(52, 103), P(68, 103)], fill=RED, width=U(3))
    poly(sd, sil, outline=OUT, ow=5)

    ell(sd, 10, 21, 110, 49, fill=BROTH, outline=OUT, ow=5)
    sd.arc(B(28, 26, 62, 44), 190, 350, fill=NOODLE, width=U(4))
    sd.arc(B(58, 25, 94, 43), 195, 345, fill=NOODLE, width=U(4))
    sd.arc(B(40, 30, 84, 45), 20, 160, fill=BROTH_D, width=U(3))

    return spr.rotate(35, expand=True, resample=RESAMPLE)


def draw_corgi(d):
    # backpack (behind the body)
    rrect(d, 168, 585, 278, 775, 16, fill=PACK, outline=OUT, ow=5)
    d.line([P(182, 645), P(264, 645)], fill=PACK_D, width=U(6))
    d.line([P(200, 588), P(190, 542)], fill=OUT, width=U(5))
    ell(d, 182, 524, 198, 540, fill=RED, outline=OUT, ow=3)

    # arms (behind torso)
    outlined_stroke(d, [(285, 650), (240, 700), (198, 726)], 30, SUIT, 5)
    outlined_stroke(d, [(480, 660), (540, 545), (578, 462)], 30, SUIT, 5)

    # legs + boots
    outlined_stroke(d, [(320, 820), (300, 860), (284, 880)], 28, SUIT, 5)
    outlined_stroke(d, [(430, 820), (452, 856), (466, 876)], 28, SUIT, 5)
    ell(d, 246, 852, 320, 908, fill=ORANGE, outline=OUT, ow=5)
    ell(d, 246, 878, 288, 908, fill=ORANGE_D)
    ell(d, 438, 852, 512, 904, fill=ORANGE, outline=OUT, ow=5)
    ell(d, 470, 876, 512, 904, fill=ORANGE_D)

    # torso
    ell(d, 255, 595, 505, 845, fill=SUIT, outline=OUT, ow=5)

    # collar, waistband, snaps
    ell(d, 308, 578, 456, 646, fill=ORANGE, outline=OUT, ow=4)
    rrect(d, 300, 798, 460, 826, 13, fill=ORANGE, outline=OUT, ow=4)
    ell(d, 343, 805, 357, 819, fill=ORANGE_D, outline=OUT, ow=3)
    ell(d, 418, 805, 432, 819, fill=ORANGE_D, outline=OUT, ow=3)

    # grey chest control panel with indicator squares + sliders
    rrect(d, 330, 658, 452, 758, 12, fill=GREY, outline=OUT, ow=4)
    rrect(d, 344, 672, 368, 696, 4, fill=RED)
    rrect(d, 378, 672, 402, 696, 4, fill=GREEN)
    rrect(d, 344, 708, 368, 732, 4, fill=YELLOW)
    rrect(d, 378, 708, 402, 732, 4, fill=BLUE)
    d.line([P(424, 672), P(424, 732)], fill=GREY_D, width=U(5))
    ell(d, 417, 682, 431, 696, fill=CREAM, outline=OUT, ow=2)
    d.line([P(440, 672), P(440, 732)], fill=GREY_D, width=U(5))
    ell(d, 433, 706, 447, 720, fill=CREAM, outline=OUT, ow=2)

    # large upright ears (behind head)
    poly(d, [(262, 374), (312, 352), (240, 212)], fill=ORANGE,
         outline=OUT, ow=5)
    poly(d, [(280, 366), (303, 358), (254, 240)], fill=ORANGE_D)
    poly(d, [(388, 352), (438, 374), (460, 212)], fill=ORANGE,
         outline=OUT, ow=5)
    poly(d, [(397, 358), (420, 366), (446, 240)], fill=ORANGE_D)

    # big head
    ell(d, 205, 345, 495, 635, fill=ORANGE, outline=OUT, ow=5)

    # white blaze on the forehead
    poly(d, [(350, 350), (378, 398), (372, 468), (350, 496), (328, 468),
             (322, 398)], fill=CREAM)

    # raised happy brows
    d.arc(B(258, 400, 324, 442), 200, 340, fill=BROW, width=U(9))
    d.arc(B(378, 400, 444, 442), 200, 340, fill=BROW, width=U(9))

    # big sparkly dark eyes with highlights
    ell(d, 269, 448, 321, 512, fill=EYE, outline=OUT, ow=3)
    ell(d, 382, 448, 434, 512, fill=EYE, outline=OUT, ow=3)
    ell(d, 277, 459, 296, 478, fill=CREAM)
    ell(d, 300, 487, 309, 496, fill=CREAM)
    ell(d, 390, 459, 409, 478, fill=CREAM)
    ell(d, 413, 487, 422, 496, fill=CREAM)
    sparkle(d, 415, 492, 5, CREAM, rot=0.4)

    # blush
    ell(d, 222, 528, 258, 556, fill=BLUSH)
    ell(d, 446, 528, 482, 556, fill=BLUSH)

    # orange muzzle, freckles, nose, wide open smile, lolling tongue
    ell(d, 270, 520, 434, 640, fill=MUZZLE, outline=OUT, ow=4)
    for (fx, fy) in ((302, 548), (312, 560), (298, 566),
                     (402, 548), (392, 560), (406, 566)):
        ell(d, fx - 3, fy - 3, fx + 3, fy + 3, fill=(198, 106, 42))
    ell(d, 336, 519, 368, 545, fill=NOSE, outline=OUT, ow=3)
    d.pieslice(B(298, 540, 412, 628), 0, 180, fill=MOUTH, outline=OUT,
               width=U(4))
    ell(d, 345, 592, 458, 656, fill=TONGUE, outline=TONGUE_D, ow=4)
    d.line([P(372, 606), P(430, 636)], fill=TONGUE_D, width=U(3))


NOODLE_PTS = [(801, 160), (752, 280), (668, 412), (585, 500),
              (490, 555), (455, 592), (436, 612)]


def draw_noodle(d):
    pts = catmull(NOODLE_PTS, 26)
    stroke(d, pts, 23, NOODLE_D)
    stroke(d, pts, 13, NOODLE)


def draw_chopsticks(d):
    outlined_stroke(d, [(598, 432), (796, 218)], 9, CHOP, 3)
    outlined_stroke(d, [(585, 445), (783, 231)], 9, CHOP, 3)
    d.line([P(558, 455), P(582, 465)], fill=ORANGE, width=U(12))
    ell(d, 564, 419, 616, 471, fill=ORANGE, outline=OUT, ow=5)


def main():
    img = Image.new("RGBA", (DEV, DEV), WALL)
    d = ImageDraw.Draw(img)
    draw_wall(d)

    img = draw_porthole(img)
    d = ImageDraw.Draw(img)

    sparkle(d, 140, 245, 15, SPARK)
    sparkle(d, 965, 585, 13, CREAM)
    sparkle(d, 225, 130, 10, CREAM)
    sparkle(d, 712, 880, 12, SPARK)
    sparkle(d, 545, 195, 9, SPARK)
    sparkle(d, 95, 640, 10, CREAM)
    bubble(d, 615, 132, 9)
    bubble(d, 508, 318, 7)
    bubble(d, 932, 428, 8)
    bubble(d, 243, 168, 6)
    bubble(d, 668, 748, 8)
    bubble(d, 180, 470, 6)

    spr = make_cup()
    img.paste(spr, (round(880 * S - spr.width / 2),
                    round(178 * S - spr.height / 2)), spr)
    d = ImageDraw.Draw(img)

    for strand, w in ((((742, 262), (714, 296), (704, 334)), 8),
                      (((884, 306), (866, 348), (880, 386)), 8),
                      (((700, 208), (678, 240), (690, 272)), 6)):
        pts = catmull(list(strand), 16)
        stroke(d, pts, w + 8, NOODLE_D)
        stroke(d, pts, w, NOODLE)
    for (dx, dy, r) in ((770, 226, 9), (748, 270, 7), (722, 318, 8),
                        (695, 372, 5.5), (650, 452, 5), (478, 570, 4)):
        droplet(d, dx, dy, r)

    draw_corgi(d)
    draw_noodle(d)
    draw_chopsticks(d)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    final = img.convert("RGB").resize((SIZE, SIZE), LANCZOS)
    final.save(os.path.join(out_dir, "entry.png"), "PNG")


if __name__ == "__main__":
    main()
