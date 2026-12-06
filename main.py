"""Draw the Cutest Puppy — a pure-stdlib program.

Draws one cute cartoon puppy (big head, huge shiny eyes, floppy ears,
pink tongue, red collar) and writes it to /output/entry.png.
Only the Python standard library is used; no network, no files read.
"""
import math
import os
import struct
import zlib

# Canvas: 800x800 output, rendered at 2x and downsampled for smooth edges.
W, H = 800, 800
S = 2
RW, RH = W * S, H * S
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
def write_png(path, pixels, w, h):
    """Encode an RGB bytearray as a PNG file (filter 0 per row)."""
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw += pixels[y * w * 3:(y + 1) * w * 3]
    data = zlib.compress(bytes(raw), 6)

    def chunk(kind, payload):
        c = struct.pack(">I", len(payload)) + kind + payload
        return c + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", data)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)
# The render buffer, RGB, at 2x resolution.
buf = bytearray(RW * RH * 3)


def hline(y, x0, x1, rgb):
    """Fill a horizontal span of the render buffer with one colour."""
    if y < 0 or y >= RH:
        return
    x0 = max(0, int(x0))
    x1 = min(RW, int(x1))
    if x1 <= x0:
        return
    base = y * RW * 3 + x0 * 3
    buf[base:base + (x1 - x0) * 3] = bytes(rgb) * (x1 - x0)


def paint_background(top, bottom):
    """Soft vertical gradient, warm cream, top to bottom."""
    for y in range(RH):
        t = y / (RH - 1)
        rgb = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        base = y * RW * 3
        buf[base:base + RW * 3] = bytes(rgb) * RW
def ellipse(cx, cy, rx, ry, rgb):
    """Fill an axis-aligned ellipse. Coords are in 800-space."""
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        dy = (y + 0.5 - cy) / ry
        if abs(dy) >= 1:
            continue
        dx = rx * math.sqrt(1 - dy * dy)
        hline(y, cx - dx, cx + dx + 1, rgb)


def circle(cx, cy, r, rgb):
    ellipse(cx, cy, r, r, rgb)
def rellipse(cx, cy, rx, ry, deg, rgb):
    """Fill a rotated ellipse (for floppy ears, brows, tail)."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    span = int(max(rx, ry)) + 1
    x0, x1 = int(cx - span), int(cx + span)
    y0, y1 = int(cy - span), int(cy + span)
    for y in range(max(0, y0), min(RH, y1 + 1)):
        for x in range(max(0, x0), min(RW, x1 + 1)):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            px = dx * ca + dy * sa
            py = -dx * sa + dy * ca
            if (px / rx) ** 2 + (py / ry) ** 2 <= 1:
                base = y * RW * 3 + x * 3
                buf[base:base + 3] = bytes(rgb)


def triangle(p1, p2, p3, rgb):
    """Fill a triangle (used for the heart shape)."""
    pts = sorted([p1, p2, p3], key=lambda p: p[1])
    (x1, y1), (x2, y2), (x3, y3) = [(p[0] * S, p[1] * S) for p in pts]
    for y in range(int(y1), int(y3) + 1):
        if y < 0 or y >= RH:
            continue
        xs = []
        for (ax, ay), (bx, by) in ((pts[0], pts[1]), (pts[1], pts[2]), (pts[0], pts[2])):
            ax, ay, bx, by = ax * S, ay * S, bx * S, by * S
            if ay == by:
                continue
            if min(ay, by) <= y + 0.5 <= max(ay, by):
                xs.append(ax + (bx - ax) * (y + 0.5 - ay) / (by - ay))
        if len(xs) >= 2:
            hline(y, min(xs), max(xs) + 1, rgb)
def heart(cx, cy, size, rgb):
    """A small heart: two circles plus a triangle below."""
    r = size * 0.52
    circle(cx - r * 0.9, cy - r * 0.35, r, rgb)
    circle(cx + r * 0.9, cy - r * 0.35, r, rgb)
    triangle((cx - r * 1.85, cy - r * 0.1), (cx + r * 1.85, cy - r * 0.1),
             (cx, cy + size * 1.15), rgb)


# Warm golden-puppy palette.
FUR = (242, 193, 132)      # golden fur
FUR_DARK = (176, 122, 69)  # floppy ears, tuft, toe lines
EAR_IN = (200, 150, 90)    # inner ear
CREAM = (255, 243, 224)    # muzzle, belly, paws
NOSE = (74, 44, 26)
EYE = (42, 26, 18)
BLUSH = (255, 179, 193)
TONGUE = (255, 158, 176)
COLLAR = (232, 93, 93)
GOLD = (245, 197, 66)
HEART = (255, 143, 163)
WHITE = (255, 255, 255)
HALO = (255, 216, 164)
def draw_scene():
    # Warm sky and a soft halo so the puppy pops out of the frame.
    paint_background((255, 227, 194), (255, 246, 232))
    circle(400, 420, 292, HALO)
    heart(148, 178, 24, HEART)
    heart(656, 148, 19, HEART)
    heart(692, 302, 14, (255, 190, 200))

    # Curled tail wagging at the puppy's side, one curled shape.
    rellipse(580, 665, 78, 42, -25, FUR)
    circle(632, 638, 26, FUR)

    # Sitting body, cream belly, back paws tucked out.
    ellipse(400, 625, 178, 128, FUR)
    ellipse(400, 655, 108, 82, CREAM)
    ellipse(262, 705, 58, 30, FUR)
    ellipse(538, 705, 58, 30, FUR)

    # Red collar peeking out at the neck, with a gold heart tag.
    ellipse(400, 545, 168, 42, COLLAR)
    circle(400, 592, 20, GOLD)
    heart(400, 590, 9, COLLAR)
def draw_head():
    # Big floppy ears first, so the head overlaps their tops.
    rellipse(208, 415, 58, 118, 12, FUR_DARK)
    rellipse(212, 430, 34, 78, 12, EAR_IN)
    rellipse(592, 415, 58, 118, -12, FUR_DARK)
    rellipse(588, 430, 34, 78, -12, EAR_IN)

    # The big round head.
    ellipse(400, 380, 205, 185, FUR)

    # A little tuft of fur on top.
    rellipse(370, 205, 18, 26, -15, FUR_DARK)
    rellipse(400, 195, 18, 30, 0, FUR_DARK)
    rellipse(430, 205, 18, 26, 15, FUR_DARK)
def draw_face():
    # Cream muzzle, two soft cheeks.
    ellipse(352, 472, 78, 56, CREAM)
    ellipse(448, 472, 78, 56, CREAM)

    # Pink tongue hanging out, with a centre line.
    ellipse(400, 508, 30, 42, TONGUE)
    ellipse(400, 512, 3, 30, (232, 110, 130))

    # Small dark nose with a shiny spot.
    ellipse(400, 438, 36, 25, NOSE)
    ellipse(388, 430, 10, 6, WHITE)

    # Huge round eyes with two sparkles each.
    for cx in (312, 488):
        ellipse(cx, 358, 44, 50, EYE)
        circle(cx - 14, 342, 15, WHITE)
        circle(cx + 14, 374, 7, WHITE)

    # Soft brows and pink blush.
    rellipse(312, 296, 30, 7, -12, FUR_DARK)
    rellipse(488, 296, 30, 7, 12, FUR_DARK)
    ellipse(262, 445, 30, 18, BLUSH)
    ellipse(538, 445, 30, 18, BLUSH)
def draw_paws():
    # Two front paws resting at the bottom, with toe lines.
    for cx in (332, 468):
        ellipse(cx, 692, 50, 56, CREAM)
    for tx in (318, 346, 454, 482):
        ellipse(tx, 700, 4, 22, FUR_DARK)
def downsample():
    """Average each 2x2 block of the render buffer into one output pixel."""
    out = bytearray(W * H * 3)
    for oy in range(H):
        for ox in range(W):
            sx, sy = ox * S, oy * S
            for c in range(3):
                total = 0
                for dy in (0, 1):
                    row = (sy + dy) * RW * 3
                    for dx in (0, 1):
                        total += buf[row + (sx + dx) * 3 + c]
                out[(oy * W + ox) * 3 + c] = total // 4
    return out


def main():
    draw_scene()
    draw_head()
    draw_face()
    draw_paws()
    pixels = downsample()
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "entry.png")
    size = write_png(path, pixels, W, H)
    print(f"drew entry.png ({W}x{H}, {size} bytes) -> {path}")


if __name__ == "__main__":
    main()

