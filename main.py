#!/usr/bin/env python3
"""The Cat Is Innocent: a saintly cat, an empty fishbowl, one huge goldfish
tail still sticking out of its mouth. Stdlib-only flat illustration rendered
at 2x and box-downsampled to a 1024x1024 PNG."""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2  # supersampling factor for clean edges


class Canvas:
    def __init__(self, w, h, colour):
        self.w, self.h = w, h
        self.px = bytearray(bytes(colour) * (w * h))

    def set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def span(self, x0, x1, y, colour):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, x0)
        x1 = min(self.w - 1, x1)
        if x1 < x0:
            return
        i = (y * self.w + x0) * 3
        self.px[i:i + (x1 - x0 + 1) * 3] = bytes(colour) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, colour):
        for y in range(int(y0 * SS), int(y1 * SS)):
            self.span(int(x0 * SS), int(x1 * SS) - 1, y, colour)

    def ellipse(self, cx, cy, rx, ry, colour):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(int(cx - dx), int(cx + dx), y, colour)

    def ring(self, cx, cy, rx, ry, thick, colour):
        # Elliptical ring: outer ellipse minus inner ellipse, row by row.
        cx, cy = cx * SS, cy * SS
        rxo, ryo = rx * SS, ry * SS
        rxi, ryi = (rx - thick) * SS, max(1.0, (ry - thick * 0.55)) * SS
        for y in range(int(cy - ryo), int(cy + ryo) + 1):
            to = (y - cy) / ryo
            if abs(to) > 1:
                continue
            dxo = rxo * math.sqrt(1 - to * to)
            ti = (y - cy) / ryi
            if abs(ti) < 1:
                dxi = rxi * math.sqrt(1 - ti * ti)
                self.span(int(cx - dxo), int(cx - dxi), y, colour)
                self.span(int(cx + dxi), int(cx + dxo), y, colour)
            else:
                self.span(int(cx - dxo), int(cx + dxo), y, colour)

    def polygon(self, points, colour):
        pts = [(x * SS, y * SS) for x, y in points]
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.span(int(nodes[i]), int(nodes[i + 1]), y, colour)

    def line(self, x0, y0, x1, y1, thick, colour):
        x0, y0, x1, y1 = x0 * SS, y0 * SS, x1 * SS, y1 * SS
        r = thick * SS / 2
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
        for s in range(steps + 1):
            t = s / steps
            cx, cy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            for y in range(int(cy - r), int(cy + r) + 1):
                dy = y - cy
                if abs(dy) > r:
                    continue
                dx = math.sqrt(r * r - dy * dy)
                self.span(int(cx - dx), int(cx + dx), y, colour)

    def arc(self, cx, cy, rx, ry, a0, a1, thick, colour):
        steps = 90
        prev = None
        for s in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * s / steps)
            p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev is not None:
                self.line(prev[0], prev[1], p[0], p[1], thick, colour)
            prev = p

    def downsample(self):
        out = bytearray(W * H * 3)
        sw = self.w
        for y in range(H):
            for x in range(W):
                base = ((y * SS) * sw + x * SS) * 3
                o = (y * W + x) * 3
                for c in range(3):
                    total = (self.px[base + c] + self.px[base + 3 + c]
                             + self.px[base + sw * 3 + c]
                             + self.px[base + sw * 3 + 3 + c])
                    out[o + c] = total // 4
        return out


# Palette: warm cream room, teal floor, charcoal cat, one loud orange clue.
CREAM = (255, 241, 214)
CREAM_D = (250, 225, 183)
TEAL = (23, 122, 116)
TEAL_D = (16, 96, 92)
RUG = (232, 150, 138)
RUG_D = (214, 124, 112)
CAT = (43, 45, 66)
CAT_D = (32, 34, 52)
WHITE = (250, 248, 243)
PINK = (244, 143, 160)
GOLD = (245, 183, 49)
GLASS = (178, 231, 238)
GLASS_D = (94, 190, 205)
WATER = (84, 178, 220)
FISH = (255, 122, 26)
FISH_D = (214, 74, 10)
FISH_L = (255, 176, 84)


def pawprint(cv, cx, cy, s, colour):
    cv.ellipse(cx, cy, 17 * s, 13 * s, colour)
    for dx, dy in ((-22, -16), (-8, -23), (8, -23), (22, -16)):
        cv.ellipse(cx + dx * s, cy + dy * s, 7 * s, 9 * s, colour)


def scene():
    cv = Canvas(W * SS, H * SS, CREAM)
    # Room: wall, a soft sun disc, floor and rug.
    cv.ellipse(120, 120, 210, 210, CREAM_D)
    cv.rect(0, 758, W, H, TEAL)
    cv.rect(0, 758, W, 776, TEAL_D)
    cv.ellipse(560, 902, 420, 98, RUG)
    cv.ellipse(560, 902, 350, 76, RUG_D)
    cv.ellipse(560, 902, 350, 70, RUG)

    # The crime scene, left: an empty fishbowl and its spilled water.
    cv.ellipse(205, 852, 190, 42, WATER)
    cv.ellipse(120, 868, 80, 24, WATER)
    cv.ellipse(300, 838, 70, 20, WATER)
    cv.ellipse(205, 688, 148, 148, GLASS)
    cv.ellipse(205, 688, 128, 128, (205, 242, 246))
    cv.ellipse(205, 760, 118, 66, WATER)          # last dregs of water
    cv.ellipse(205, 736, 118, 30, (140, 210, 238))
    cv.ring(205, 688, 148, 148, 13, GLASS_D)
    cv.ellipse(205, 556, 104, 30, GLASS_D)        # rim
    cv.ellipse(205, 556, 88, 21, (225, 248, 250))
    cv.arc(138, 640, 52, 74, 150, 245, 15, WHITE)  # glass shine
    for bx, by, br in ((168, 716, 11), (232, 700, 8), (205, 742, 6)):
        cv.ring(bx, by, br, br, 4, WHITE)          # bubbles, no fish

    # Wet pawprints: the trail from bowl to culprit.
    pawprint(cv, 392, 880, 1.0, WATER)
    pawprint(cv, 478, 922, 1.05, WATER)
    pawprint(cv, 420, 812, 0.85, WATER)

    # Cat tail curled neatly along the rug in front (behind the paws).
    cv.arc(612, 884, 318, 84, 12, 168, 54, CAT)
    cv.ellipse(318, 922, 52, 30, WHITE)            # tail tip

    # Ears, then the big serene head.
    cv.polygon([(448, 300), (452, 128), (590, 232)], CAT)
    cv.polygon([(776, 300), (772, 128), (634, 232)], CAT)
    cv.polygon([(478, 272), (482, 182), (552, 238)], PINK)
    cv.polygon([(746, 272), (742, 182), (672, 238)], PINK)

    # Sitting body, white chest, neat front legs, paws together.
    cv.ellipse(612, 706, 248, 282, CAT)
    cv.ellipse(420, 838, 118, 92, CAT)             # haunches
    cv.ellipse(804, 838, 118, 92, CAT)
    cv.ellipse(612, 714, 122, 196, WHITE)
    cv.ellipse(548, 796, 46, 138, CAT)
    cv.ellipse(676, 796, 46, 138, CAT)
    cv.ellipse(540, 934, 62, 34, WHITE)
    cv.ellipse(684, 934, 62, 34, WHITE)
    for tx in (518, 548, 662, 692):                # toe lines
        cv.line(tx, 918, tx, 946, 6, CAT_D)

    cv.ellipse(612, 372, 214, 198, CAT)            # head
    cv.ellipse(612, 452, 118, 86, WHITE)           # muzzle patch

    # A halo. Pure innocence, obviously.
    cv.ring(612, 118, 158, 42, 26, GOLD)
    cv.ring(612, 118, 158, 42, 10, (255, 214, 110))

    # Face: eyes serenely shut in contented arcs, tiny smug mouth.
    cv.arc(516, 372, 54, 40, 185, 355, 16, WHITE)
    cv.arc(708, 372, 54, 40, 185, 355, 16, WHITE)
    cv.polygon([(588, 430), (636, 430), (612, 458)], PINK)   # nose
    cv.arc(588, 466, 26, 18, 20, 160, 9, CAT_D)               # mouth, left
    cv.ellipse(462, 448, 42, 26, (244, 160, 160))             # blush
    cv.ellipse(762, 448, 42, 26, (244, 160, 160))
    for sx, ex, ey in ((-1, 330, 420), (-1, 322, 462), (-1, 338, 504)):
        cv.line(500, 452 + (ey - 462) // 2, ex, ey, 7, (200, 204, 220))
    for ex, ey in ((894, 408), (902, 452), (886, 496)):
        cv.line(724, 452 + (ey - 462) // 2, ex, ey, 7, (200, 204, 220))

    # THE CLUE: one enormous forked goldfish tail, still sticking out of
    # the perfectly innocent mouth, dripping. Each lobe is a curved leaf.
    def lobe(base, tip, width, colour):
        bx, by = base
        tx, ty = tip
        dx, dy = tx - bx, ty - by
        length = math.hypot(dx, dy)
        nx, ny = -dy / length, dx / length
        side_a, side_b = [], []
        for s in range(21):
            t = s / 20
            w = width * math.sin(math.pi * min(1.0, t * 1.08)) ** 0.8
            cx, cy = bx + dx * t, by + dy * t
            side_a.append((cx + nx * w, cy + ny * w))
            side_b.append((cx - nx * w, cy - ny * w))
        cv.polygon(side_a + side_b[::-1], colour)

    # Held by its tail in that innocent mouth: the whole goldfish,
    # still dripping, eye wide open at the viewer. Case closed.
    lobe((738, 466), (772, 348), 40, FISH)         # upper tail lobe
    lobe((738, 484), (772, 600), 40, FISH)         # lower tail lobe
    cv.polygon([(636, 448), (756, 442), (756, 506), (640, 498)], FISH)
    cv.ellipse(862, 474, 118, 90, FISH)            # fish body
    cv.ellipse(862, 502, 100, 60, FISH_L)          # pale belly
    cv.polygon([(812, 398), (868, 340), (896, 402)], FISH_D)   # dorsal fin
    cv.polygon([(842, 540), (900, 598), (912, 532)], FISH_D)   # side fin
    for sx in (818, 856):                          # scale arcs
        cv.arc(sx, 474, 28, 50, 300, 60, 7, FISH_D)
    cv.ellipse(916, 446, 27, 27, WHITE)            # the fish's eye
    cv.ellipse(920, 446, 14, 14, CAT_D)
    cv.ellipse(925, 440, 5, 5, WHITE)
    cv.arc(946, 492, 20, 16, 110, 250, 8, FISH_D)  # its little mouth
    cv.line(640, 448, 644, 498, 16, FISH_D)        # where mouth meets fish
    for dx, dy, dr in ((806, 586, 15), (884, 664, 12), (742, 640, 10)):
        cv.polygon([(dx, dy - dr * 2), (dx - dr, dy + dr),
                    (dx + dr, dy + dr)], WATER)   # drips
        cv.ellipse(dx, dy + dr // 2, dr, dr, WATER)
    return cv


def write_png(path, rgb):
    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.dirname(
        os.path.abspath(__file__))
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), scene().downsample())


if __name__ == "__main__":
    main()
