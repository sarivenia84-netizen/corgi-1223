"""make.fun entry: corgi astronaut slurping ramen in zero gravity.

Competition slug: u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8

A flat vector-style illustration of a cheerful corgi astronaut floating
in zero gravity by a window over Earth, slurping cup ramen with
chopsticks — one noodle stretching from the cup to its outstretched
tongue. Drawn at 2048x2048, Lanczos-downscaled to exactly 1024x1024, and
saved as PNG to $MAKEFUN_OUTPUT_DIR/entry.png (default /output).

Deterministic: every random draw is seeded, so reruns are byte-identical.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2048
HX, HY, HR = 1024, 1090, 880  # porthole centre and radius


def p(cx, cy, r, deg):
    a = math.radians(deg)
    return (cx + r * math.cos(a), cy + r * math.sin(a))


def blob(d, cx, cy, r, n, seed, fill):
    random.seed(seed)
    d.polygon([p(cx, cy, r * random.uniform(0.62, 1.18), i * 360 / n) for i in range(n)],
              fill=fill)


def main():
    img = Image.new("RGB", (S, S), (30, 34, 50))
    d = ImageDraw.Draw(img)
    for yy in range(0, S, 340):
        d.line([(0, yy), (S, yy)], fill=(24, 27, 42), width=8)
    for xx in range(0, S, 340):
        d.line([(xx, 0), (xx, S)], fill=(24, 27, 42), width=8)
    d.rounded_rectangle([120, 210, 700, 250], 20, fill=(70, 220, 170))
    for i, col in enumerate([(255, 110, 90), (255, 190, 80), (110, 210, 255)]):
        d.ellipse([180 + i * 70, 300, 236 + i * 70, 356], outline=col, width=10)

    scene = Image.new("RGB", (S, S), (0, 0, 0))
    sd = ImageDraw.Draw(scene)
    # seeded starfield: keeps every run byte-identical
    random.seed(20261223)
    for _ in range(500):
        x, y = random.randrange(S), random.randrange(S)
        r = random.choice([1, 1, 1, 2, 2, 3, 4])
        b = random.randint(150, 255)
        sd.ellipse([x - r, y - r, x + r, y + r], fill=(b, b, min(255, b + 12)))
    ex, ey, er = 1420, 1560, 900
    sd.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(36, 96, 186))
    land = [(58, 134, 88), (74, 162, 96), (46, 112, 70)]
    blob(sd, ex - 320, ey - 420, 260, 9, 3, land[0])
    blob(sd, ex + 200, ey - 140, 210, 8, 5, land[1])
    blob(sd, ex - 100, ey + 320, 300, 10, 8, land[2])
    blob(sd, ex + 460, ey + 460, 160, 7, 13, land[0])
    blob(sd, ex - 580, ey + 100, 170, 7, 21, land[1])
    # fluffy clouds: blurred white ellipse clusters
    cl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    cld = ImageDraw.Draw(cl)
    for cx, cy, cr, sdn in [(1240, 760, 150, 31), (1680, 1040, 170, 33),
                            (940, 1320, 140, 37), (1400, 1560, 150, 41),
                            (1760, 1370, 130, 43), (1240, 1180, 110, 47)]:
        random.seed(sdn)
        for _ in range(6):
            ox, oy = random.randint(-cr, cr), random.randint(-cr // 2, cr // 2)
            rr = cr * random.uniform(0.5, 1.0)
            cld.ellipse([cx + ox - rr, cy + oy - rr // 2,
                         cx + ox + rr, cy + oy + rr // 2], fill=(240, 244, 250, 235))
    cl = cl.filter(ImageFilter.GaussianBlur(22))
    scene.paste(Image.alpha_composite(scene.convert("RGBA"), cl).convert("RGB"), (0, 0))
    sd = ImageDraw.Draw(scene)
    sd.ellipse([ex - er - 6, ey - er - 6, ex + er + 6, ey + er + 6],
               outline=(120, 180, 255), width=14)

    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse([HX - HR, HY - HR, HX + HR, HY + HR], fill=255)
    img.paste(scene, (0, 0), mask)

    d = ImageDraw.Draw(img)
    for rr, col, w in [(HR + 100, (142, 150, 170), 110), (HR + 40, (94, 102, 124), 80),
                       (HR + 8, (196, 204, 220), 24)]:
        d.ellipse([HX - rr, HY - rr, HX + rr, HY + rr], outline=col, width=w)
    for i in range(36):
        x, y = p(HX, HY, HR + 62, i * 10 + 5)
        d.ellipse([x - 18, y - 18, x + 18, y + 18], fill=(66, 72, 94))
        d.ellipse([x - 9, y - 12, x + 7, y + 6], fill=(178, 186, 204))
    d.arc([HX - HR + 260, HY - HR + 260, HX + HR - 500, HY + HR - 500],
          start=170, end=245, fill=(205, 222, 250), width=34)
    d.arc([HX - HR + 360, HY - HR + 360, HX + HR - 620, HY + HR - 620],
          start=175, end=235, fill=(160, 190, 240), width=16)

    # ---- corgi astronaut ----
    cg = Image.new("RGBA", (1500, 1500), (0, 0, 0, 0))
    g = ImageDraw.Draw(cg)
    C = (252, 252, 254)
    O = (240, 150, 60)
    OR = (226, 88, 44)

    g.rounded_rectangle([300, 620, 540, 1060], 80, fill=(198, 205, 220))
    for yy in (700, 810, 920):
        g.rounded_rectangle([340, yy, 500, yy + 44], 20, fill=(158, 166, 188))
    g.rounded_rectangle([520, 1120, 700, 1330], 80, fill=C)
    g.rounded_rectangle([860, 1140, 1040, 1320], 80, fill=C)
    g.rounded_rectangle([480, 1280, 720, 1420], 70, fill=OR)
    g.rounded_rectangle([845, 1250, 1085, 1390], 70, fill=OR)
    g.ellipse([500, 1330, 545, 1395], fill=(255, 255, 255))
    g.ellipse([865, 1300, 910, 1365], fill=(255, 255, 255))
    g.rounded_rectangle([470, 600, 1090, 1180], 190, fill=C)
    g.rounded_rectangle([470, 600, 1090, 1180], 190, outline=OR, width=26)
    g.rounded_rectangle([640, 760, 980, 950], 36, fill=(118, 128, 154))
    for i, col in enumerate([(90, 220, 140), (255, 200, 90), (120, 180, 255)]):
        g.rectangle([680 + i * 90, 800, 745 + i * 90, 848], fill=col)
    g.rectangle([680, 880, 940, 915], fill=(88, 98, 124))
    # suit snaps (small, lower torso)
    g.ellipse([770, 1020, 812, 1062], fill=OR)
    g.ellipse([770, 1090, 812, 1132], fill=OR)
    g.rounded_rectangle([400, 640, 620, 820], 80, fill=C)
    g.rounded_rectangle([950, 660, 1180, 860], 80, fill=C)
    g.ellipse([330, 590, 470, 730], fill=OR)
    g.ellipse([1130, 630, 1280, 780], fill=OR)
    g.ellipse([350, 610, 440, 700], fill=(255, 240, 235))
    g.ellipse([1155, 650, 1250, 740], fill=(255, 240, 235))
    hx, hy = 760, 420
    g.ellipse([hx - 380, hy - 320, hx + 380, hy + 300], fill=(236, 241, 249))
    g.ellipse([hx - 340, hy - 280, hx + 340, hy + 260], fill=(210, 224, 244))
    g.ellipse([hx - 300, hy - 240, hx + 300, hy + 220], fill=(36, 46, 76))
    g.arc([hx - 280, hy - 260, hx + 120, hy + 80], start=200, end=250,
          fill=(150, 180, 230), width=22)
    g.arc([hx - 240, hy - 220, hx + 180, hy + 120], start=205, end=240,
          fill=(90, 120, 180), width=12)
    g.ellipse([hx - 340, hy - 280, hx + 340, hy + 260], outline=(246, 250, 255), width=14)

    f = ImageDraw.Draw(cg)
    f.polygon([(520, 220), (600, 40), (660, 260)], fill=O)
    f.polygon([(1000, 220), (920, 40), (860, 260)], fill=O)
    f.polygon([(540, 216), (592, 88), (636, 252)], fill=(180, 110, 40))
    f.polygon([(980, 216), (928, 88), (884, 252)], fill=(180, 110, 40))
    f.ellipse([500, 180, 1020, 540], fill=O)
    f.polygon([(690, 190), (770, 180), (750, 400), (710, 400)], fill=(255, 244, 230))
    f.ellipse([630, 340, 920, 530], fill=(255, 244, 230))
    f.ellipse([600, 260, 690, 350], fill=(30, 24, 20))
    f.ellipse([830, 260, 920, 350], fill=(30, 24, 20))
    f.ellipse([616, 272, 662, 320], fill=(255, 255, 255))
    f.ellipse([846, 272, 892, 320], fill=(255, 255, 255))
    f.arc([580, 210, 700, 300], start=190, end=330, fill=(160, 92, 26), width=16)
    f.arc([820, 210, 940, 300], start=210, end=350, fill=(160, 92, 26), width=16)
    f.arc([650, 400, 900, 500], start=15, end=165, fill=(120, 60, 40), width=18)
    f.ellipse([710, 420, 845, 510], fill=(226, 88, 110))
    f.ellipse([745, 408, 805, 455], fill=(246, 130, 140))

    cg = cg.rotate(-8, expand=True, resample=Image.BICUBIC)
    img.paste(cg, (170, 470), cg)
    d = ImageDraw.Draw(img)

    # chopsticks: held in the right glove, reaching up to the cup
    d.line([(1300, 1160), (1520, 800)], fill=(214, 160, 96), width=26)
    d.line([(1350, 1220), (1570, 850)], fill=(228, 180, 116), width=26)

    # ---- cup ramen ----
    cup = Image.new("RGBA", (760, 600), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cup)
    cd.polygon([(110, 80), (650, 80), (590, 560), (170, 560)], fill=(240, 240, 244))
    cd.polygon([(110, 80), (650, 80), (636, 140), (124, 140)], fill=(255, 255, 255))
    cd.rounded_rectangle([130, 220, 630, 380], 24, fill=(214, 40, 40))
    cd.ellipse([270, 245, 430, 360], fill=(250, 225, 190))
    cd.ellipse([306, 272, 396, 334], fill=(214, 40, 40))
    cd.rectangle([450, 255, 590, 288], fill=(255, 230, 230))
    cd.rectangle([450, 315, 555, 348], fill=(255, 230, 230))
    cd.ellipse([90, 36, 670, 148], fill=(226, 226, 232))
    cd.ellipse([120, 52, 640, 136], fill=(196, 128, 58))
    cd.ellipse([175, 68, 400, 122], fill=(226, 172, 96))
    for x0, x1, off in [(180, 300, 0), (330, 440, 8), (460, 545, 4)]:
        cd.line([(x0, 92 + off), (x1, 82 + off)], fill=(246, 214, 130), width=22)
    cup = cup.rotate(22, expand=True, resample=Image.BICUBIC)
    img.paste(cup, (1380, 210), cup)
    d = ImageDraw.Draw(img)

    def squig(pts, w=20):
        d.line(pts, fill=(238, 198, 110), width=w, joint="curve")

    def wave(x0, y0, x1, y1, amp):
        return [(x0 + (x1 - x0) * i / 24, y0 + (y1 - y0) * i / 24
                 + amp * math.sin(i / 24 * 9) * (1 - abs(i / 12 - 1) * 0.4))
                for i in range(25)]

    squig(wave(1500, 480, 1600, 300, 40))
    squig(wave(1640, 500, 1780, 380, 44))
    squig(wave(1440, 500, 1330, 330, 36))
    # noodle from cup to tongue, dipping under the right ear
    squig([(1520, 560), (1420, 740), (1300, 950), (1150, 1080), (1020, 1050)], 22)
    for x, y, r in [(1240, 300, 40), (1830, 300, 32), (1400, 190, 22), (1180, 420, 26)]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(214, 150, 70))
        d.ellipse([x - r + 8, y - r + 8, x - r + r, y - r + r], fill=(242, 198, 122))
    for x, y, r in [(300, 520, 30), (520, 430, 20), (1900, 900, 26), (1830, 1660, 30)]:
        d.line([(x - r, y), (x + r, y)], fill=(255, 250, 220), width=9)
        d.line([(x, y - r), (x, y + r)], fill=(255, 250, 220), width=9)
    for x, y, r in [(1500, 1750, 34), (1620, 1690, 22), (1390, 1830, 18)]:
        d.ellipse([x - r, y - r, x + r, y + r], outline=(160, 180, 220), width=7)

    img = img.resize((1024, 1024), Image.LANCZOS)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    img.save(out_path, "PNG")
    print("wrote", out_path)


if __name__ == "__main__":
    main()
