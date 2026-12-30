#!/usr/bin/env python3
"""The Cat Who Definitely Didn't.

A single code-drawn illustration (no external assets, no network, stdlib only):
an orange cat sits beside a sofa wearing an expression of complete innocence,
while the sofa beside it is comprehensively shredded -- stuffing bursting out
of the armrest, scratch marks, fur tufts, a cat-shaped dent in the cushion and
a toppled cushion on the floor. One small puff of stuffing clings to the cat's
whisker. That is the whole joke, and it has to read at thumbnail size.

Rendering: a tiny raster canvas (filled rects / ellipses / polygons / thick
lines) drawn at 2x and box-downsampled for smooth edges, then encoded as PNG
by hand with zlib + struct.
"""

import math
import os
import struct
import zlib

W, H = 1200, 900
SS = 2  # supersampling factor


# --------------------------------------------------------------------------
# Tiny raster canvas
# --------------------------------------------------------------------------
class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def _span(self, y, x1, x2, color):
        if y < 0 or y >= self.h:
            return
        x1 = max(0, int(x1))
        x2 = min(self.w - 1, int(x2))
        if x2 < x1:
            return
        row = y * self.w * 3
        seg = bytes(color) * (x2 - x1 + 1)
        self.px[row + x1 * 3: row + (x2 + 1) * 3] = seg

    def rect(self, x, y, w, h, color):
        for yy in range(int(y), int(y + h)):
            self._span(yy, x, x + w - 1, color)

    def rounded_rect(self, x, y, w, h, r, color):
        r = min(r, w / 2, h / 2)
        for yy in range(int(y), int(y + h)):
            dy = 0
            if yy < y + r:
                dy = (y + r) - yy
            elif yy > y + h - r:
                dy = yy - (y + h - r)
            inset = 0
            if dy:
                inset = r - math.sqrt(max(0.0, r * r - dy * dy))
            self._span(yy, x + inset, x + w - 1 - inset, color)

    def ellipse(self, cx, cy, rx, ry, color):
        if rx <= 0 or ry <= 0:
            return
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            t = (yy - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self._span(yy, cx - dx, cx + dx, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def polygon(self, pts, color):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yy < y2) or (y2 <= yy < y1):
                    nodes.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self._span(yy, nodes[i], nodes[i + 1], color)

    def line(self, x1, y1, x2, y2, width, color):
        dist = math.hypot(x2 - x1, y2 - y1)
        steps = max(1, int(dist / max(1.0, width * 0.35)))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, color)

    def polyline(self, pts, width, color):
        for a, b in zip(pts, pts[1:]):
            self.line(a[0], a[1], b[0], b[1], width, color)

    def arc(self, cx, cy, rx, ry, a1, a2, width, color):
        steps = 60
        prev = None
        for i in range(steps + 1):
            a = a1 + (a2 - a1) * i / steps
            p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev:
                self.line(prev[0], prev[1], p[0], p[1], width, color)
            prev = p


def downsample(big, ss):
    w, h = big.w // ss, big.h // ss
    out = Canvas(w, h)
    src, dst = big.px, out.px
    bw = big.w
    for y in range(h):
        for x in range(w):
            r = g = b = 0
            for dy in range(ss):
                base = ((y * ss + dy) * bw + x * ss) * 3
                for dx in range(ss):
                    i = base + dx * 3
                    r += src[i]
                    g += src[i + 1]
                    b += src[i + 2]
            o = (y * w + x) * 3
            n = ss * ss
            dst[o], dst[o + 1], dst[o + 2] = r // n, g // n, b // n
    return out


def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


# --------------------------------------------------------------------------
# Palette -- warm living room, teal sofa against an orange cat
# --------------------------------------------------------------------------
WALL = (246, 226, 196)
WALL_SHADE = (238, 210, 172)
FLOOR = (196, 138, 92)
FLOOR_LINE = (176, 118, 74)
RUG = (214, 96, 84)
RUG_RING = (232, 150, 120)
SOFA = (38, 122, 128)
SOFA_DARK = (28, 96, 104)
SOFA_LIGHT = (58, 146, 150)
CUSHION = (46, 134, 138)
STUFFING = (252, 248, 238)
STUFFING_SHADE = (232, 222, 200)
SCRATCH = (190, 226, 222)
TEAR = (20, 70, 78)
CAT = (240, 148, 62)
CAT_DARK = (214, 112, 40)
CAT_CREAM = (253, 232, 200)
CAT_PINK = (244, 150, 150)
INK = (52, 38, 32)
WHITE = (255, 255, 255)
WOOD = (120, 76, 48)


def draw(c):
    s = SS  # scale helper: all coordinates below are in logical 1200x900

    def R(x, y, w, h, col):
        c.rect(x * s, y * s, w * s, h * s, col)

    def RR(x, y, w, h, r, col):
        c.rounded_rect(x * s, y * s, w * s, h * s, r * s, col)

    def E(cx, cy, rx, ry, col):
        c.ellipse(cx * s, cy * s, rx * s, ry * s, col)

    def Ci(cx, cy, r, col):
        c.circle(cx * s, cy * s, r * s, col)

    def P(pts, col):
        c.polygon([(x * s, y * s) for x, y in pts], col)

    def L(x1, y1, x2, y2, w, col):
        c.line(x1 * s, y1 * s, x2 * s, y2 * s, w * s, col)

    def PL(pts, w, col):
        c.polyline([(x * s, y * s) for x, y in pts], w * s, col)

    def A(cx, cy, rx, ry, a1, a2, w, col):
        c.arc(cx * s, cy * s, rx * s, ry * s, a1, a2, w * s, col)

    # ---- room -------------------------------------------------------------
    R(0, 0, W, 640, WALL)
    R(0, 600, W, 40, WALL_SHADE)          # skirting shadow band
    R(0, 640, W, 260, FLOOR)
    for i, fy in enumerate(range(678, 900, 44)):
        R(0, fy, W, 4, FLOOR_LINE)
    # picture frame on the wall (a plain landscape blob, no text)
    RR(880, 70, 230, 170, 10, WOOD)
    RR(896, 86, 198, 138, 6, (250, 240, 214))
    Ci(1035, 130, 26, (244, 178, 84))
    P([(896, 224), (960, 150), (1010, 224)], (120, 168, 120))
    P([(980, 224), (1045, 140), (1094, 224)], (92, 142, 104))
    # floor lamp, far left
    L(96, 640, 96, 300, 10, WOOD)
    P([(52, 300), (140, 300), (122, 205), (70, 205)], (250, 205, 130))
    E(96, 648, 52, 12, WOOD)
    # rug
    E(640, 800, 520, 92, RUG)
    E(640, 800, 440, 72, RUG_RING)
    E(640, 800, 368, 54, RUG)

    # ---- sofa (center-right, the victim) ----------------------------------
    # shadow
    E(760, 742, 360, 40, (170, 112, 72))
    # legs
    R(468, 688, 26, 52, WOOD)
    R(1036, 688, 26, 52, WOOD)
    # backrest
    RR(440, 300, 660, 300, 46, SOFA)
    RR(440, 300, 660, 60, 30, SOFA_LIGHT)
    # back cushions
    RR(560, 330, 250, 210, 34, CUSHION)
    RR(826, 330, 250, 210, 34, CUSHION)
    # seat base
    RR(440, 520, 660, 190, 36, SOFA_DARK)
    # seat cushions
    RR(552, 520, 262, 96, 28, CUSHION)
    RR(826, 520, 262, 96, 28, CUSHION)
    # right armrest (intact -- the control group)
    RR(1010, 400, 110, 300, 44, SOFA)
    RR(1026, 412, 78, 26, 13, SOFA_LIGHT)
    # left armrest (the crime scene)
    RR(420, 400, 130, 310, 44, SOFA)
    RR(438, 412, 94, 26, 13, SOFA_LIGHT)

    # cat-shaped dent in the left seat cushion: just a sagging shadow arc
    # where a cat clearly naps every day, fur left behind inside it
    A(672, 562, 92, 28, math.radians(30), math.radians(150), 6, SOFA_DARK)
    A(672, 556, 70, 20, math.radians(35), math.radians(145), 4, (40, 122, 128))

    # ---- the evidence: shredded left armrest ------------------------------
    # big tear with stuffing bursting out: dark jagged hole, stuffing kept
    # INSIDE its outline, torn fabric flaps folded back over the edges
    P([(436, 462), (478, 438), (506, 466), (544, 458), (540, 516),
       (552, 556), (508, 592), (514, 624), (462, 618), (438, 572),
       (424, 520), (444, 496)], TEAR)
    for cx, cy, r in [(480, 492, 30), (514, 516, 26), (466, 540, 24),
                      (500, 566, 27), (458, 500, 18), (522, 478, 16)]:
        Ci(cx, cy, r, STUFFING)
    for cx, cy, r in [(492, 514, 14), (480, 554, 12), (516, 542, 10)]:
        Ci(cx, cy, r, STUFFING_SHADE)
    # fabric flaps (teal triangles) peeling away from the hole
    P([(436, 462), (478, 438), (466, 492)], SOFA_DARK)
    P([(544, 458), (540, 516), (502, 486)], SOFA_DARK)
    P([(514, 624), (462, 618), (488, 576)], SOFA_DARK)
    P([(424, 520), (438, 572), (462, 528)], SOFA)
    # stuffing spilling down the side and onto the floor
    for cx, cy, r in [(446, 620, 20), (470, 648, 17), (438, 668, 15)]:
        Ci(cx, cy, r, STUFFING)
    # scratch marks: short curved claw slashes in groups of three, each
    # group raked diagonally the way a paw actually drags
    def claws(x, y, ln, gap=20):
        for i in range(3):
            sx = x + i * gap
            PL([(sx, y + (i % 2) * 6), (sx - ln * 0.28, y + ln * 0.55),
                (sx - ln * 0.42, y + ln)], 6, SCRATCH)
    claws(584, 362, 66)        # left back cushion
    claws(866, 536, 48)        # right seat cushion
    claws(950, 380, 54)        # right back cushion corner
    # loose threads hanging from the tear
    PL([(470, 596), (458, 640), (466, 676)], 4, STUFFING_SHADE)
    PL([(512, 590), (524, 632), (514, 664)], 4, STUFFING_SHADE)
    # stray orange hairs in the dent, unmistakably his
    for dx, dy in [(-26, -3), (-12, -7), (2, -8), (16, -5), (27, 0)]:
        L(672, 580, 672 + dx, 580 + dy, 4, CAT)

    # toppled throw cushion: knocked off the sofa, leaning against its
    # front at a drunken angle, clawed, stuffing escaping one corner.
    # Rotated superellipse = puffy square with soft corners.
    def cushion(cx, cy, hw, hh, ang, col, dy=0):
        pts = []
        for i in range(48):
            t = 2 * math.pi * i / 48
            ct, st = math.cos(t), math.sin(t)
            px = hw * math.copysign(abs(ct) ** 0.55, ct)
            py = hh * math.copysign(abs(st) ** 0.55, st)
            pts.append((cx + px * math.cos(ang) - py * math.sin(ang),
                        cy + dy + px * math.sin(ang) + py * math.cos(ang)))
        P(pts, col)
    cushion(812, 726, 96, 96, -0.30, SOFA_DARK, dy=8)
    cushion(812, 726, 96, 96, -0.30, (224, 164, 92))
    cushion(812, 722, 74, 74, -0.30, (238, 186, 116))
    cushion(812, 724, 66, 66, -0.30, (224, 164, 92))
    Ci(812, 724, 9, (196, 138, 72))        # button tuft
    claws(772, 676, 44, gap=18)
    Ci(902, 800, 16, STUFFING)
    Ci(884, 814, 11, STUFFING)
    # stuffing trail across the rug toward the cat
    for cx, cy, r in [(560, 756, 16), (512, 776, 13), (466, 792, 11), (428, 806, 9)]:
        Ci(cx, cy, r, STUFFING)

    # ---- the cat (foreground left, innocence itself) ----------------------
    E(300, 836, 168, 30, (186, 92, 78))    # shadow on rug
    # body: a tidy sitting loaf
    E(300, 690, 128, 150, CAT)
    E(300, 716, 82, 112, CAT_CREAM)        # cream chest/belly
    # haunches
    E(196, 756, 52, 78, CAT)
    E(404, 756, 52, 78, CAT)
    # tail wrapped neatly around his feet in front, tip tucked by his paw
    A(300, 786, 148, 52, math.radians(12), math.radians(168), 32, CAT)
    # tabby stripes on the back/shoulders
    for x, y in [(216, 612), (384, 612), (204, 664), (396, 664)]:
        L(x - 18, y, x + 18, y + 10, 10, CAT_DARK)
    # front legs straight down, paws pressed neatly together
    RR(262, 700, 34, 118, 16, CAT)
    RR(304, 700, 34, 118, 16, CAT)
    E(279, 824, 30, 17, CAT_CREAM)
    E(321, 824, 30, 17, CAT_CREAM)
    L(279, 812, 279, 832, 4, CAT_DARK)     # toe lines
    L(321, 812, 321, 832, 4, CAT_DARK)
    # ears, upright and alert (nothing to hide)
    P([(206, 430), (196, 316), (282, 386)], CAT)
    P([(394, 430), (404, 316), (318, 386)], CAT)
    P([(218, 414), (212, 344), (262, 388)], CAT_PINK)
    P([(382, 414), (388, 344), (338, 388)], CAT_PINK)
    # head: big, round, front and centre
    E(300, 470, 128, 112, CAT)
    E(300, 522, 74, 52, CAT_CREAM)         # muzzle patch
    # forehead tabby stripes
    for x in (262, 300, 338):
        L(x, 372, x, 404, 9, CAT_DARK)
    # HUGE innocent eyes, gazing up and away to the upper left
    for cx in (248, 352):
        E(cx, 462, 34, 42, WHITE)
        Ci(cx - 12, 446, 19, INK)          # pupils pushed up-left = "who, me?"
        Ci(cx - 18, 438, 7, WHITE)         # sparkle
        Ci(cx - 4, 456, 3.5, WHITE)
    # brows lifted high and short: the universal face of blamelessness
    A(248, 418, 26, 14, math.radians(215), math.radians(325), 6, CAT_DARK)
    A(352, 418, 26, 14, math.radians(215), math.radians(325), 6, CAT_DARK)
    # tiny pink nose and a small, prim mouth
    P([(288, 512), (312, 512), (300, 528)], CAT_PINK)
    A(288, 528, 13, 10, math.radians(15), math.radians(160), 5, INK)
    A(312, 528, 13, 10, math.radians(20), math.radians(165), 5, INK)
    # blush, because he is adorable and surely incapable of vandalism
    E(208, 516, 24, 13, (248, 178, 152))
    E(392, 516, 24, 13, (248, 178, 152))
    # whiskers fanned wide
    for dy, tilt in [(-14, -16), (0, -2), (14, 12)]:
        L(232, 516 + dy, 140, 516 + dy + tilt, 4, WHITE)
        L(368, 516 + dy, 460, 516 + dy + tilt, 4, WHITE)
    # THE TELL: one puff of sofa stuffing stuck to the side of his head,
    # silhouetted against the wall so it cannot be missed, thread dangling
    Ci(424, 402, 17, STUFFING)
    Ci(440, 414, 12, STUFFING)
    Ci(416, 418, 11, STUFFING_SHADE)
    PL([(432, 424), (442, 448), (436, 466)], 4, STUFFING_SHADE)
    # ...and a matching wisp caught on his left paw
    Ci(262, 804, 12, STUFFING)
    Ci(276, 794, 8, STUFFING)


def main():
    big = Canvas(W * SS, H * SS)
    draw(big)
    img = downsample(big, SS)
    out = "/output/entry.png"
    local = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    try:
        os.makedirs("/output", exist_ok=True)
        write_png(img, out)
    except OSError:
        # Fallback only if the primary /output write fails.
        out = local
        write_png(img, out)
    else:
        # Best-effort preview copy next to the script. The repo may be
        # read-only in the grader sandbox, so never let this crash the
        # program after a successful /output write.
        if os.path.abspath(local) != os.path.abspath(out):
            try:
                write_png(img, local)
            except OSError:
                pass
    print(f"wrote {out} ({img.w}x{img.h})")


if __name__ == "__main__":
    main()
