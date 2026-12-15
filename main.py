#!/usr/bin/env python3
"""Draw the deny-everything retriever cartoon to entry.png.

Editorial-cartoon scene: a golden retriever sits proudly in the
middle of a teal sofa whose centre cushion has exploded. White
stuffing is everywhere -- a cloud behind him, puffs in the air,
drifts on the rug, one piece on his head -- while his half-lidded,
deadpan stare at the viewer says, with total confidence, that
nothing happened here.

Pure Python standard library only: a tiny scanline rasterizer over
a bytearray pixel buffer plus a zlib/struct PNG encoder. No PIL or
any other third-party package is required, so this runs in a bare
grader image.
"""

import math
import os
import random
import struct
import zlib

W = H = 1024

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
WHITE = (255, 255, 255)


class Canvas:
    """Minimal RGB rasterizer: filled spans, ellipses, polygons."""

    def __init__(self, width, height, background):
        self.w = width
        self.h = height
        self.px = bytearray(bytes(background) * (width * height))

    def hline(self, x0, x1, y, color):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, int(math.ceil(x0)))
        x1 = min(self.w - 1, int(math.floor(x1)))
        if x1 < x0:
            return
        start = (y * self.w + x0) * 3
        self.px[start:start + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, int(y0)), min(self.h - 1, int(y1)) + 1):
            self.hline(x0, x1, y, color)

    def ellipse(self, x0, y0, x1, y1, fill=None, outline=None, width=1):
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        rx, ry = max(0.5, (x1 - x0) / 2.0), max(0.5, (y1 - y0) / 2.0)
        for y in range(max(0, int(math.floor(y0))),
                       min(self.h - 1, int(math.ceil(y1))) + 1):
            t = (y + 0.5 - cy) / ry
            if abs(t) >= 1.0:
                continue
            dx = rx * math.sqrt(1.0 - t * t)
            if fill is not None:
                self.hline(cx - dx, cx + dx, y, fill)
            if outline is not None:
                irx, iry = rx - width, ry - width
                if irx > 0 and iry > 0:
                    it = (y + 0.5 - cy) / iry
                    if abs(it) < 1.0:
                        idx = irx * math.sqrt(1.0 - it * it)
                        self.hline(cx - dx, cx - idx, y, outline)
                        self.hline(cx + idx, cx + dx, y, outline)
                        continue
                self.hline(cx - dx, cx + dx, y, outline)

    def rounded_rect(self, x0, y0, x1, y1, radius, fill=None,
                     outline=None, width=1):
        r = min(radius, (x1 - x0) / 2.0, (y1 - y0) / 2.0)
        for y in range(max(0, int(math.floor(y0))),
                       min(self.h - 1, int(math.ceil(y1))) + 1):
            yc = y + 0.5
            if yc < y0 + r:
                dy = (y0 + r) - yc
            elif yc > y1 - r:
                dy = yc - (y1 - r)
            else:
                dy = 0.0
            inset = r - math.sqrt(max(0.0, r * r - dy * dy)) if dy else 0.0
            if fill is not None:
                self.hline(x0 + inset, x1 - inset, y, fill)
            if outline is not None:
                # Ring: repaint the outer `width` px of the row span,
                # plus full rows within `width` of the top/bottom.
                if yc < y0 + width or yc > y1 - width:
                    self.hline(x0 + inset, x1 - inset, y, outline)
                else:
                    self.hline(x0 + inset, x0 + inset + width, y, outline)
                    self.hline(x1 - inset - width, x1 - inset, y, outline)

    def polygon(self, points, fill=None, outline=None, width=1):
        if fill is not None:
            ys = [p[1] for p in points]
            for y in range(max(0, int(math.floor(min(ys)))),
                           min(self.h - 1, int(math.ceil(max(ys)))) + 1):
                yc = y + 0.5
                nodes = []
                n = len(points)
                for i in range(n):
                    ax, ay = points[i]
                    bx, by = points[(i + 1) % n]
                    if (ay <= yc < by) or (by <= yc < ay):
                        nodes.append(ax + (yc - ay) * (bx - ax) / (by - ay))
                nodes.sort()
                for i in range(0, len(nodes) - 1, 2):
                    self.hline(nodes[i], nodes[i + 1], y, fill)
        if outline is not None:
            n = len(points)
            for i in range(n):
                self.line(points[i], points[(i + 1) % n], outline, width)

    def line(self, p0, p1, color, width=1):
        x0, y0 = p0
        x1, y1 = p1
        steps = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * 2))
        r = width / 2.0
        for i in range(steps + 1):
            t = i / steps
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            self.ellipse(x - r, y - r, x + r, y + r, fill=color)

    def arc(self, x0, y0, x1, y1, start_deg, end_deg, color, width=1):
        """Arc like PIL's: 0 deg at 3 o'clock, increasing clockwise."""
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        rx, ry = (x1 - x0) / 2.0, (y1 - y0) / 2.0
        steps = max(8, int(abs(end_deg - start_deg) * 2))
        prev = None
        for i in range(steps + 1):
            a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
            pt = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev is not None:
                self.line(prev, pt, color, width)
            prev = pt

    def top_half_ellipse(self, x0, y0, x1, y1, color):
        """Filled upper half of an ellipse (a heavy eyelid)."""
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        rx, ry = (x1 - x0) / 2.0, (y1 - y0) / 2.0
        for y in range(max(0, int(math.floor(y0))), int(cy) + 1):
            t = (y + 0.5 - cy) / ry
            if abs(t) >= 1.0:
                continue
            dx = rx * math.sqrt(1.0 - t * t)
            self.hline(cx - dx, cx + dx, y, color)

    def to_png(self):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)  # filter type: none
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(tag, data):
            body = tag + data
            return (struct.pack(">I", len(data)) + body
                    + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n"
                + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
                + chunk(b"IEND", b""))


def puff(d, cx, cy, r, rng, fill=FLUFF):
    """One cloud-like ball of sofa stuffing."""
    for _ in range(7):
        a = rng.uniform(0, math.tau)
        dist = rng.uniform(0, r * 0.55)
        rr = r * rng.uniform(0.45, 0.75)
        x, y = cx + dist * math.cos(a), cy + dist * math.sin(a) * 0.8
        d.ellipse(x - rr, y - rr * 0.85, x + rr, y + rr * 0.85, fill=fill)
    d.ellipse(cx - r * 0.4, cy - r * 0.35, cx + r * 0.4, cy + r * 0.35,
              fill=fill)


def rotated(points, cx, cy, deg):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca - (y - cy) * sa,
             cy + (x - cx) * sa + (y - cy) * ca) for x, y in points]


def draw_scene():
    rng = random.Random(20261215)
    d = Canvas(W, H, WALL)

    # Wall panel + floor + rug
    d.rect(0, 0, W, 760, WALL)
    d.rect(0, 760, W, H, (226, 199, 164))
    d.ellipse(70, 800, 954, 990, fill=RUG, outline=RUG_EDGE, width=6)
    d.ellipse(150, 835, 874, 955, outline=RUG_EDGE, width=4)

    # Picture frame on the wall, knocked crooked by the blast:
    # a 240x180 frame centred near (206, 156), tilted 9 degrees,
    # with a little golden dog portrait inside.
    fcx, fcy = 206, 156
    outer = [(fcx - 116, fcy - 86), (fcx + 116, fcy - 86),
             (fcx + 116, fcy + 86), (fcx - 116, fcy + 86)]
    inner = [(fcx - 102, fcy - 72), (fcx + 102, fcy - 72),
             (fcx + 102, fcy + 72), (fcx - 102, fcy + 72)]
    d.polygon(rotated(outer, fcx, fcy, 9), fill=(150, 105, 70))
    d.polygon(rotated(inner, fcx, fcy, 9), fill=(255, 250, 238))
    d.ellipse(fcx - 35, fcy - 35, fcx + 35, fcy + 35,
              fill=GOLD_LIGHT, outline=GOLD_DARK, width=5)
    d.polygon(rotated([(fcx - 15, fcy - 20), (fcx - 32, fcy + 25),
                       (fcx - 2, fcy + 12)], fcx, fcy, 9), fill=GOLD_DARK)
    d.polygon(rotated([(fcx + 15, fcy - 20), (fcx + 32, fcy + 25),
                       (fcx + 2, fcy + 12)], fcx, fcy, 9), fill=GOLD_DARK)

    # ---- Sofa ----
    # Back
    d.rounded_rect(150, 330, 874, 700, 60, fill=TEAL_DARK)
    d.rounded_rect(175, 355, 849, 675, 50, fill=TEAL)
    # Back cushions (left/right intact, centre one burst open)
    d.rounded_rect(195, 380, 420, 620, 42, fill=TEAL_LIGHT)
    d.rounded_rect(604, 380, 829, 620, 42, fill=TEAL_LIGHT)
    # Seat base
    d.rounded_rect(140, 620, 884, 800, 46, fill=TEAL_DARK)
    d.rounded_rect(165, 635, 859, 775, 40, fill=TEAL)
    # Seat cushions
    d.rounded_rect(190, 640, 425, 755, 36, fill=TEAL_LIGHT)
    d.rounded_rect(599, 640, 834, 755, 36, fill=TEAL_LIGHT)
    # Arms
    d.rounded_rect(105, 500, 225, 790, 52, fill=TEAL_DARK)
    d.rounded_rect(799, 500, 919, 790, 52, fill=TEAL_DARK)
    d.rounded_rect(122, 518, 208, 770, 42, fill=TEAL)
    d.rounded_rect(816, 518, 902, 770, 42, fill=TEAL)
    # Feet
    for x in (185, 795):
        d.rounded_rect(x, 790, x + 44, 845, 10, fill=(120, 82, 52))

    # Exploded centre cushion: torn teal flaps + burst seam
    d.polygon([(425, 640), (512, 585), (470, 720), (430, 750)],
              fill=TEAL_LIGHT, outline=TEAL_DARK)
    d.polygon([(599, 640), (512, 585), (554, 720), (594, 750)],
              fill=TEAL_LIGHT, outline=TEAL_DARK)
    d.polygon([(440, 760), (512, 700), (584, 760), (512, 790)],
              fill=TEAL, outline=TEAL_DARK)
    # Stuffing cloud erupting behind/around the dog
    for cx, cy, r in [(512, 520, 150), (400, 560, 95), (624, 560, 95),
                      (452, 640, 90), (572, 640, 90), (512, 680, 105)]:
        puff(d, cx, cy, r, rng)

    # ---- Golden retriever, planted proudly in the wreckage ----
    # Tail thumping out to the right, very pleased with itself
    d.polygon([(610, 700), (760, 640), (800, 690), (660, 760)],
              fill=GOLD_DARK)
    d.ellipse(735, 632, 812, 700, fill=GOLD)
    # Body (sitting, chest out)
    d.ellipse(392, 520, 632, 790, fill=GOLD)
    d.ellipse(442, 560, 582, 780, fill=CREAM_FUR)  # chest
    # Haunches + front legs
    d.ellipse(368, 660, 478, 800, fill=GOLD_DARK)
    d.ellipse(546, 660, 656, 800, fill=GOLD_DARK)
    d.rounded_rect(448, 660, 500, 800, 24, fill=GOLD)
    d.rounded_rect(524, 660, 576, 800, 24, fill=GOLD)
    # Paws, planted wide like he owns the place
    d.ellipse(428, 778, 512, 822, fill=GOLD_LIGHT, outline=GOLD_DARK,
              width=4)
    d.ellipse(512, 778, 596, 822, fill=GOLD_LIGHT, outline=GOLD_DARK,
              width=4)
    for x in (458, 482, 542, 566):
        d.line((x, 790), (x, 812), GOLD_DARK, width=4)
    # One paw draped over a fluff ball, casual
    puff(d, 648, 770, 52, rng)
    d.ellipse(600, 712, 682, 782, fill=GOLD)
    d.ellipse(618, 752, 692, 796, fill=GOLD_LIGHT, outline=GOLD_DARK,
              width=4)

    # Head
    d.ellipse(392, 300, 632, 545, fill=GOLD)
    # Ears, floppy and unbothered
    d.polygon([(420, 330), (352, 400), (378, 545), (448, 500)],
              fill=GOLD_DARK)
    d.polygon([(604, 330), (672, 400), (646, 545), (576, 500)],
              fill=GOLD_DARK)
    d.ellipse(360, 385, 450, 555, fill=GOLD_DARK)
    d.ellipse(574, 385, 664, 555, fill=GOLD_DARK)
    # Forehead tuft + the incriminating fluff on top
    d.polygon([(470, 308), (512, 262), (554, 308), (512, 330)],
              fill=GOLD_LIGHT)
    puff(d, 566, 292, 40, rng)
    # Muzzle
    d.ellipse(448, 430, 576, 545, fill=CREAM_FUR)
    d.ellipse(478, 448, 546, 500, fill=INK)  # nose
    d.ellipse(492, 456, 518, 474, fill=(120, 100, 92))  # nose shine
    # Flat, unbothered mouth -- a straight line of innocence
    d.line((512, 500), (512, 520), INK, width=5)
    d.line((478, 524), (546, 524), INK, width=5)
    # Tongue tip peeking out, zero remorse
    d.rounded_rect(496, 524, 528, 556, 14, fill=PINK,
                   outline=(198, 110, 110), width=3)
    d.line((512, 530), (512, 548), (198, 110, 110), width=3)
    # Deadpan half-lidded eyes, straight at the viewer
    for cx in (458, 566):
        d.ellipse(cx - 30, 392, cx + 30, 442, fill=WHITE)
        d.ellipse(cx - 15, 402, cx + 15, 436, fill=INK)
        d.ellipse(cx - 6, 406, cx + 4, 416, fill=WHITE)
        # Heavy eyelid: the look of a dog who has never done
        # anything wrong in his entire life.
        d.top_half_ellipse(cx - 32, 386, cx + 32, 446, GOLD_DARK)
        d.line((cx - 32, 416), (cx + 32, 416), INK, width=5)
    # Raised innocent brows
    d.arc(424, 356, 492, 396, 200, 335, GOLD_DARK, width=8)
    d.arc(532, 356, 600, 396, 205, 340, GOLD_DARK, width=8)
    # Cheek blush of pure innocence
    d.ellipse(404, 462, 452, 492, fill=(244, 190, 150))
    d.ellipse(572, 462, 620, 492, fill=(244, 190, 150))

    # Red collar with a gold tag: a respectable, law-abiding dog.
    d.rounded_rect(440, 552, 584, 584, 16, fill=(190, 60, 55),
                   outline=(150, 42, 40), width=3)
    d.ellipse(497, 578, 527, 608, fill=GOLD_LIGHT, outline=GOLD_DARK,
              width=3)
    d.ellipse(508, 587, 516, 595, fill=GOLD_DARK)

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
    # seam stitches ripped open -- the evidence he is denying.
    d.polygon([(392, 600), (300, 540), (330, 660), (400, 680)],
              fill=TEAL_LIGHT, outline=TEAL_DARK)
    d.polygon([(632, 600), (724, 540), (694, 660), (624, 680)],
              fill=TEAL_LIGHT, outline=TEAL_DARK)
    for i in range(5):
        x = 322 + i * 16
        d.line((x, 566 + i * 20), (x + 12, 578 + i * 20), CREAM, width=5)
        x = 702 - i * 16
        d.line((x, 566 + i * 20), (x - 12, 578 + i * 20), CREAM, width=5)
    puff(d, 348, 612, 44, rng)
    puff(d, 676, 612, 44, rng)

    # A few shaded puffs for depth
    for cx, cy, r in [(210, 760, 38), (814, 760, 38), (452, 862, 34)]:
        puff(d, cx, cy, r, rng, fill=FLUFF_SHADE)

    # Paw-print trail through the fluff drifts on the rug -- the
    # getaway route he is also denying.
    for cx, cy in [(300, 940), (392, 918), (640, 918), (724, 940)]:
        d.ellipse(cx - 16, cy - 10, cx + 16, cy + 12, fill=FLUFF_SHADE)
        for dx in (-20, -7, 7, 20):
            d.ellipse(cx + dx - 6, cy - 24, cx + dx + 6, cy - 12,
                      fill=FLUFF_SHADE)

    return d


def main() -> None:
    os.umask(0o022)
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(output_dir, exist_ok=True)
    canvas = draw_scene()
    if (canvas.w, canvas.h) != (1024, 1024):
        raise ValueError("canvas must be 1024x1024")
    png = canvas.to_png()
    if len(png) > 1024 * 1024:
        raise ValueError("entry.png exceeds 1 MiB")
    output_path = os.path.join(output_dir, "entry.png")
    with open(output_path, "wb") as fh:
        fh.write(png)
    os.chmod(output_path, 0o644)


if __name__ == "__main__":
    main()
