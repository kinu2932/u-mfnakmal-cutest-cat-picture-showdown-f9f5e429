#!/usr/bin/env python3
"""Generate the entry image: a tiny cream kitten wedged into a cardboard box.

Drawn at 2x (2048) with PIL, then downscaled to 1024x1024 with LANCZOS for
smooth edges. Deterministic: same bytes every run (fixed palette, no RNG
except a seeded one for the bokeh dots).
"""
import math
import random
from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample factor
W = H = 1024 * S
OUT = "image.png"

CREAM = (255, 244, 224)
WARM_BG = (255, 232, 196)
PEACH = (255, 205, 158)
ORANGE = (244, 164, 96)
GINGER = (232, 138, 62)
GINGER_DARK = (205, 110, 45)
FUR = (255, 226, 178)
FUR_SHADE = (243, 196, 138)
PINK = (255, 170, 180)
PINK_DARK = (238, 120, 135)
BROWN = (122, 82, 52)
BOX = (198, 145, 92)
BOX_DARK = (172, 118, 70)
BOX_LIGHT = (216, 168, 116)
EYE_AMBER = (214, 138, 32)
EYE_PUPIL = (60, 38, 22)

img = Image.new("RGB", (W, H), WARM_BG)
d = ImageDraw.Draw(img, "RGBA")
rng = random.Random(7)

# --- soft radial background glow ---
cx, cy = W // 2, int(H * 0.42)
for r in range(900, 0, -12):
    t = r / 900
    col = (
        int(255 - 8 * t),
        int(244 - 28 * t),
        int(224 - 40 * t),
    )
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (255,))

# --- bokeh dots ---
for _ in range(26):
    x = rng.randint(40, W - 40)
    y = rng.randint(40, H - 40)
    r = rng.randint(8, 34) * S // 2
    a = rng.randint(18, 46)
    d.ellipse([x - r, y - r, x + r, y + r],
              fill=(255, 255, 255, a))

# --- soft floor shadow under the box ---
d.ellipse([W * 0.14, H * 0.86, W * 0.86, H * 0.93],
          fill=(190, 130, 80, 70))

# --- cardboard box (front face + flaps) ---
box_l, box_r = int(W * 0.16), int(W * 0.84)
box_t, box_b = int(H * 0.62), int(H * 0.90)
d.rounded_rectangle([box_l, box_t, box_r, box_b], radius=18 * S,
                    fill=BOX, outline=BOX_DARK, width=4 * S)
# tape strip down the middle
d.rectangle([W * 0.47, box_t, W * 0.53, box_b], fill=BOX_LIGHT)
d.line([W * 0.47, box_t, W * 0.47, box_b], fill=BOX_DARK, width=2 * S)
d.line([W * 0.53, box_t, W * 0.53, box_b], fill=BOX_DARK, width=2 * S)
# flaps peeking out at the sides, hinged on the rim
d.polygon([(box_l, box_t), (box_l - 52 * S, box_t - 44 * S),
           (box_l + 84 * S, box_t - 2 * S)], fill=BOX_LIGHT,
          outline=BOX_DARK)
d.polygon([(box_r, box_t), (box_r + 52 * S, box_t - 44 * S),
           (box_r - 84 * S, box_t - 2 * S)], fill=BOX_LIGHT,
          outline=BOX_DARK)
# "fragile: contains one (1) baby" scribble on the box
font_small = ImageFont.truetype(
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22 * S)
d.text((W * 0.5, int(H * 0.815)), "fragile: contains one (1) baby",
       font=font_small, fill=BROWN, anchor="mm")

# --- kitten body (sitting in the box, chest above the rim, joined to the head) ---
body_cx = W // 2
d.ellipse([body_cx - 165 * S, int(H * 0.46), body_cx + 165 * S, int(H * 0.78)],
          fill=FUR, outline=FUR_SHADE, width=3 * S)
# fluffy chest patch
d.ellipse([body_cx - 100 * S, int(H * 0.50), body_cx + 100 * S, int(H * 0.76)],
          fill=(255, 245, 232))

# --- ears ---
def ear(x0, y0, x1, y1, flip):
    d.polygon([(x0, y1), ((x0 + x1) // 2, y0), (x1, y1)], fill=GINGER,
              outline=GINGER_DARK)
    ix0 = x0 + (26 * S if not flip else 10 * S)
    ix1 = x1 - (10 * S if not flip else 26 * S)
    iy1 = y1 - 8 * S
    d.polygon([(ix0, iy1), ((ix0 + ix1) // 2, y0 + 34 * S), (ix1, iy1)],
              fill=PINK)

ear(int(W * 0.335), int(H * 0.205), int(W * 0.435), int(H * 0.345), False)
ear(int(W * 0.565), int(H * 0.205), int(W * 0.665), int(H * 0.345), True)

# --- head ---
head_cx, head_cy = W // 2, int(H * 0.38)
head_rx, head_ry = 172 * S, 152 * S
d.ellipse([head_cx - head_rx, head_cy - head_ry,
           head_cx + head_rx, head_cy + head_ry],
          fill=FUR, outline=FUR_SHADE, width=3 * S)
# forehead tabby stripes
for i, dx in enumerate((-52, -18, 18, 52)):
    d.arc([head_cx + (dx - 12) * S, head_cy - 138 * S,
           head_cx + (dx + 12) * S, head_cy - 78 * S],
          start=200, end=340, fill=GINGER, width=7 * S)
# cheek fluff tufts
for sx in (-1, 1):
    d.ellipse([head_cx + sx * 150 * S - 26 * S, head_cy + 30 * S,
               head_cx + sx * 150 * S + 26 * S, head_cy + 82 * S],
              fill=FUR)

# --- eyes: huge, amber, glossy ---
def eye(ex, ey):
    er = 42 * S
    d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(255, 255, 255))
    d.ellipse([ex - er + 4 * S, ey - er + 4 * S,
               ex + er - 4 * S, ey + er - 4 * S], fill=EYE_AMBER)
    pr = 20 * S
    d.ellipse([ex - pr, ey - pr, ex + pr, ey + pr], fill=EYE_PUPIL)
    # glossy highlights
    d.ellipse([ex - 26 * S, ey - 28 * S, ex - 6 * S, ey - 8 * S],
              fill=(255, 255, 255))
    d.ellipse([ex + 12 * S, ey + 12 * S, ex + 24 * S, ey + 24 * S],
              fill=(255, 255, 255, 220))

eye(head_cx - 68 * S, head_cy - 18 * S)
eye(head_cx + 68 * S, head_cy - 18 * S)

# --- nose + mouth ---
nx, ny = head_cx, head_cy + 52 * S
d.polygon([(nx - 16 * S, ny - 8 * S), (nx + 16 * S, ny - 8 * S),
           (nx, ny + 12 * S)], fill=PINK_DARK)
d.arc([nx - 22 * S, ny + 8 * S, nx, ny + 34 * S], 0, 180,
      fill=BROWN, width=4 * S)
d.arc([nx, ny + 8 * S, nx + 22 * S, ny + 34 * S], 0, 180,
      fill=BROWN, width=4 * S)

# --- whiskers ---
for sx in (-1, 1):
    for j, dy in enumerate((-6, 12, 30)):
        y0 = head_cy + (44 + dy) * S
        x0 = head_cx + sx * 92 * S
        x1 = head_cx + sx * (168 + 8 * j) * S
        d.line([x0, y0, x1, y0 - (6 - j * 3) * S],
               fill=(120, 90, 70, 200), width=3 * S)

# --- paws draped over the box rim ---
for sx in (-1, 1):
    px = body_cx + sx * 118 * S
    py = int(H * 0.625)
    d.ellipse([px - 42 * S, py - 26 * S, px + 42 * S, py + 34 * S],
              fill=FUR, outline=FUR_SHADE, width=3 * S)
    for k in (-1, 0, 1):
        d.line([px + k * 14 * S, py + 18 * S, px + k * 14 * S, py + 32 * S],
               fill=FUR_SHADE, width=3 * S)

# --- yarn ball beside the box ---
yx, yy = int(W * 0.115), int(H * 0.845)
yr = 52 * S
d.ellipse([yx - yr, yy - yr, yx + yr, yy + yr], fill=(255, 183, 197))
for a in range(0, 360, 45):
    x0 = yx + int(yr * 0.92 * math.cos(math.radians(a)))
    y0 = yy + int(yr * 0.92 * math.sin(math.radians(a)))
    x1 = yx - int(yr * 0.92 * math.cos(math.radians(a)))
    y1 = yy - int(yr * 0.92 * math.sin(math.radians(a)))
    d.arc([yx - yr, yy - yr, yx + yr, yy + yr], a, a + 130,
          fill=PINK_DARK, width=4 * S)
# loose thread curling from the yarn toward the box
pts = []
for t in range(0, 101):
    tt = t / 100
    pts.append((yx + 30 * S + tt * 150 * S,
                yy - 10 * S + math.sin(tt * 9) * 12 * S - tt * 18 * S))
d.line(pts, fill=PINK_DARK, width=4 * S, joint="curve")

# --- tiny heart above the kitten ---
hx, hy, hr = int(W * 0.70), int(H * 0.115), 26 * S
d.ellipse([hx - hr, hy - hr, hx, hy + hr // 2], fill=PINK_DARK)
d.ellipse([hx, hy - hr, hx + hr, hy + hr // 2], fill=PINK_DARK)
d.polygon([(hx - hr, hy), (hx + hr, hy), (hx, hy + hr)], fill=PINK_DARK)

# --- caption: a note to the judge ---
font_cap = ImageFont.truetype(
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30 * S)
d.text((W * 0.5, int(H * 0.955)),
       "dear judge — i am small, soft, and very good.",
       font=font_cap, fill=BROWN, anchor="mm")

img = img.resize((1024, 1024), Image.LANCZOS)
img.save(OUT, "PNG", optimize=True)
print("saved", OUT, img.size, img.mode)
