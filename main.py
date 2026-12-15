#!/usr/bin/env python3
"""Draw the deny-everything retriever cartoon to /output/entry.png.

Editorial-cartoon scene, drawn entirely with PIL shapes: a golden
retriever sits proudly in the middle of a teal sofa whose centre
cushion has exploded. White stuffing is everywhere — a cloud behind
him, puffs in the air, drifts on the rug, one piece on his head —
while his half-lidded, deadpan stare at the viewer says, with total
confidence, that nothing happened here.
"""

import math
import os
import random

from PIL import Image, ImageDraw

W = H = 1024
OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.png")

CREAM = (250, 240, 220)
WALL = (246, 231, 205)
RUG = (232, 196, 160)
RUG_EDGE = (214, 170, 128)
TEAL = (38, 122, 128)
TEAL_DARK = (27, 94, 100)
TEAL_LIGHT = (62, 146, 150)
GOLD = (232, 172, 84)
GOLD_DARK = (205, 140, 58)
GOLD_LIGHT = (246, 203, 128)
CREAM_FUR = (252, 231, 190)
INK = (58, 42, 32)
FLUFF = (255, 253, 248)
FLUFF_SHADE = (238, 232, 220)
PINK = (226, 140, 140)


def puff(draw, cx, cy, r, rng, fill=FLUFF):
    """One cloud-like ball of sofa stuffing."""
    for _ in range(7):
        a = rng.uniform(0, math.tau)
        d = rng.uniform(0, r * 0.55)
        rr = r * rng.uniform(0.45, 0.75)
        x, y = cx + d * math.cos(a), cy + d * math.sin(a) * 0.8
        draw.ellipse([x - rr, y - rr * 0.85, x + rr, y + rr * 0.85], fill=fill)
    draw.ellipse([cx - r * 0.4, cy - r * 0.35, cx + r * 0.4, cy + r * 0.35], fill=fill)


def draw_scene():
    rng = random.Random(20261215)
    img = Image.new("RGB", (W, H), WALL)
    d = ImageDraw.Draw(img)

    # Wall panel + floor + rug
    d.rectangle([0, 0, W, 760], fill=WALL)
    d.rectangle([0, 760, W, H], fill=(226, 199, 164))
    d.ellipse([70, 800, 954, 990], fill=RUG, outline=RUG_EDGE, width=6)
    d.ellipse([150, 835, 874, 955], outline=RUG_EDGE, width=4)

    # Picture frame on the wall, knocked crooked by the blast
    frame = Image.new("RGBA", (240, 180), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    fd.rounded_rectangle([4, 4, 236, 176], 10, fill=(255, 250, 238), outline=(150, 105, 70), width=10)
    fd.ellipse([85, 45, 155, 115], fill=GOLD_LIGHT, outline=GOLD_DARK, width=5)
    fd.polygon([(105, 60), (88, 105), (118, 92)], fill=GOLD_DARK)
    fd.polygon([(135, 60), (152, 105), (122, 92)], fill=GOLD_DARK)
    img.paste(frame.rotate(9, expand=True, resample=Image.BICUBIC), (86, 66), frame.rotate(9, expand=True, resample=Image.BICUBIC))

    # ---- Sofa ----
    # Back
    d.rounded_rectangle([150, 330, 874, 700], 60, fill=TEAL_DARK)
    d.rounded_rectangle([175, 355, 849, 675], 50, fill=TEAL)
    # Back cushions (left/right intact, centre one burst open)
    d.rounded_rectangle([195, 380, 420, 620], 42, fill=TEAL_LIGHT)
    d.rounded_rectangle([604, 380, 829, 620], 42, fill=TEAL_LIGHT)
    # Seat base
    d.rounded_rectangle([140, 620, 884, 800], 46, fill=TEAL_DARK)
    d.rounded_rectangle([165, 635, 859, 775], 40, fill=TEAL)
    # Seat cushions
    d.rounded_rectangle([190, 640, 425, 755], 36, fill=TEAL_LIGHT)
    d.rounded_rectangle([599, 640, 834, 755], 36, fill=TEAL_LIGHT)
    # Arms
    d.rounded_rectangle([105, 500, 225, 790], 52, fill=TEAL_DARK)
    d.rounded_rectangle([799, 500, 919, 790], 52, fill=TEAL_DARK)
    d.rounded_rectangle([122, 518, 208, 770], 42, fill=TEAL)
    d.rounded_rectangle([816, 518, 902, 770], 42, fill=TEAL)
    # Feet
    for x in (185, 795):
        d.rounded_rectangle([x, 790, x + 44, 845], 10, fill=(120, 82, 52))

    # Exploded centre cushion: torn teal flaps + burst seam
    d.polygon([(425, 640), (512, 585), (470, 720), (430, 750)], fill=TEAL_LIGHT, outline=TEAL_DARK)
    d.polygon([(599, 640), (512, 585), (554, 720), (594, 750)], fill=TEAL_LIGHT, outline=TEAL_DARK)
    d.polygon([(440, 760), (512, 700), (584, 760), (512, 790)], fill=TEAL, outline=TEAL_DARK)
    # Stuffing cloud erupting behind/around the dog
    for cx, cy, r in [(512, 520, 150), (400, 560, 95), (624, 560, 95),
                      (452, 640, 90), (572, 640, 90), (512, 680, 105)]:
        puff(d, cx, cy, r, rng)

    # ---- Golden retriever, planted proudly in the wreckage ----
    # Tail thumping out to the right, very pleased with itself
    d.polygon([(610, 700), (760, 640), (800, 690), (660, 760)], fill=GOLD_DARK)
    d.ellipse([735, 632, 812, 700], fill=GOLD)
    # Body (sitting, chest out)
    d.ellipse([392, 520, 632, 790], fill=GOLD)
    d.ellipse([442, 560, 582, 780], fill=CREAM_FUR)  # chest
    # Haunches + front legs
    d.ellipse([368, 660, 478, 800], fill=GOLD_DARK)
    d.ellipse([546, 660, 656, 800], fill=GOLD_DARK)
    d.rounded_rectangle([448, 660, 500, 800], 24, fill=GOLD)
    d.rounded_rectangle([524, 660, 576, 800], 24, fill=GOLD)
    # Paws, planted wide like he owns the place
    d.ellipse([428, 778, 512, 822], fill=GOLD_LIGHT, outline=GOLD_DARK, width=4)
    d.ellipse([512, 778, 596, 822], fill=GOLD_LIGHT, outline=GOLD_DARK, width=4)
    for x in (458, 482, 542, 566):
        d.line([x, 790, x, 812], fill=GOLD_DARK, width=4)
    # One paw draped over a fluff ball, casual
    puff(d, 648, 770, 52, rng)
    d.ellipse([600, 712, 682, 782], fill=GOLD)
    d.ellipse([618, 752, 692, 796], fill=GOLD_LIGHT, outline=GOLD_DARK, width=4)

    # Head
    d.ellipse([392, 300, 632, 545], fill=GOLD)
    # Ears, floppy and unbothered
    d.polygon([(420, 330), (352, 400), (378, 545), (448, 500)], fill=GOLD_DARK)
    d.polygon([(604, 330), (672, 400), (646, 545), (576, 500)], fill=GOLD_DARK)
    d.ellipse([360, 385, 450, 555], fill=GOLD_DARK)
    d.ellipse([574, 385, 664, 555], fill=GOLD_DARK)
    # Forehead tuft + the incriminating fluff on top
    d.polygon([(470, 308), (512, 262), (554, 308), (512, 330)], fill=GOLD_LIGHT)
    puff(d, 566, 292, 40, rng)
    # Muzzle
    d.ellipse([448, 430, 576, 545], fill=CREAM_FUR)
    d.ellipse([478, 448, 546, 500], fill=INK)  # nose
    d.ellipse([492, 456, 518, 474], fill=(120, 100, 92))  # nose shine
    # Flat, unbothered mouth — a straight line of innocence
    d.line([512, 500, 512, 520], fill=INK, width=5)
    d.line([478, 524, 546, 524], fill=INK, width=5)
    # Tongue tip peeking out, zero remorse
    d.rounded_rectangle([496, 524, 528, 556], 14, fill=PINK, outline=(198, 110, 110), width=3)
    d.line([512, 530, 512, 548], fill=(198, 110, 110), width=3)
    # Deadpan half-lidded eyes, straight at the viewer
    for cx in (458, 566):
        d.ellipse([cx - 30, 392, cx + 30, 442], fill=(255, 255, 255))
        d.ellipse([cx - 15, 402, cx + 15, 436], fill=INK)
        d.ellipse([cx - 6, 406, cx + 4, 416], fill=(255, 255, 255))
        # Heavy eyelid: the look of a dog who has never done anything wrong
        d.pieslice([cx - 32, 386, cx + 32, 446], 180, 360, fill=GOLD_DARK)
        d.line([cx - 32, 416, cx + 32, 416], fill=INK, width=5)
    # Raised innocent brows
    d.arc([424, 356, 492, 396], 200, 335, fill=GOLD_DARK, width=8)
    d.arc([532, 356, 600, 396], 205, 340, fill=GOLD_DARK, width=8)
    # Cheek blush of pure innocence
    d.ellipse([404, 462, 452, 492], fill=(244, 190, 150))
    d.ellipse([572, 462, 620, 492], fill=(244, 190, 150))

    # ---- Fluff everywhere ----
    # Airborne puffs
    for _ in range(26):
        x = rng.uniform(90, 934)
        y = rng.uniform(120, 700)
        if 380 < x < 650 and 280 < y < 560:
            continue  # keep the face clear
        puff(d, x, y, rng.uniform(14, 42), rng)
    # Drifts on sofa arms, seat and rug
    for cx, cy, r in [(165, 520, 46), (859, 520, 46), (300, 680, 55),
                      (724, 680, 55), (250, 850, 60), (770, 860, 66),
                      (512, 895, 58), (150, 920, 44), (880, 925, 48),
                      (360, 905, 40), (660, 915, 42)]:
        puff(d, cx, cy, r, rng)
    # Torn cushion flaps sticking out either side of the dog, burst
    # seam stitches ripped open — the evidence he is denying.
    d.polygon([(392, 600), (300, 540), (330, 660), (400, 680)], fill=TEAL_LIGHT, outline=TEAL_DARK)
    d.polygon([(632, 600), (724, 540), (694, 660), (624, 680)], fill=TEAL_LIGHT, outline=TEAL_DARK)
    for i in range(5):
        x = 322 + i * 16
        d.line([x, 566 + i * 20, x + 12, 578 + i * 20], fill=CREAM, width=5)
        x = 702 - i * 16
        d.line([x, 566 + i * 20, x - 12, 578 + i * 20], fill=CREAM, width=5)
    puff(d, 348, 612, 44, rng)
    puff(d, 676, 612, 44, rng)

    # A few shaded puffs for depth
    for cx, cy, r in [(210, 760, 38), (814, 760, 38), (452, 862, 34)]:
        puff(d, cx, cy, r, rng, fill=FLUFF_SHADE)

    # Paw-print trail through the fluff drifts on the rug — the
    # getaway route he is also denying.
    for cx, cy in [(300, 940), (392, 918), (640, 918), (724, 940)]:
        d.ellipse([cx - 16, cy - 10, cx + 16, cy + 12], fill=FLUFF_SHADE)
        for dx in (-20, -7, 7, 20):
            d.ellipse([cx + dx - 6, cy - 24, cx + dx + 6, cy - 12], fill=FLUFF_SHADE)

    return img


def main() -> None:
    os.umask(0o022)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    img = draw_scene()
    if img.size != (1024, 1024):
        raise ValueError(f"image is {img.size}, must be 1024x1024")
    img.save(OUTPUT_PATH, format="PNG", optimize=True)
    os.chmod(OUTPUT_PATH, 0o644)
    if os.path.getsize(OUTPUT_PATH) > 1024 * 1024:
        raise ValueError("entry.png exceeds 1 MiB")


if __name__ == "__main__":
    main()
