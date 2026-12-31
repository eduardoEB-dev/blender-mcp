"""Biscuit joint for the split cap halves (clicker3d.py --split): 2 flat biscuits, alignment only (user 2026-12-17).
Same slot shape as the sanitizer holder: 45 deg chamfered mouth, straight walls, 45 deg peaked roof (prints without supports).
One biscuit is longer than the other, so the halves only fit together one way. Pure numpy/shapely + math, no Blender."""
import math

SW, BT, CH = 2.4, 2.0, 0.4          # slot width, biscuit thickness, mouth chamfer
DEPTH, ROOF, SOLID = 1.5, 1.2, 0.8  # straight wall depth per half, peak height, solid mm left above the peak
GAP = 0.4                           # slot longer than the biscuit (total)
BH = 2 * (DEPTH + (SW - BT) / 2) - 0.4   # biscuit height standing in both slots
REACH = DEPTH + ROOF + SOLID        # each half must be this thick over a slot
LENS = ((10.0, 6.0), (8.0, 5.0))    # (front, back) biscuit lengths to try


def rect(s, grow=0.0):
    """Slot outline corners (counterclockwise), grown by 'grow' per side."""
    (cx, cy), (ux, uy) = s["c"], s["u"]; a, b = s["len"] / 2 + GAP / 2 + grow, SW / 2 + grow
    return [(cx + i * a * ux - j * b * uy, cy + i * a * uy + j * b * ux) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def place(band, center, avoid=None):
    """2 slots on opposite sides of center, as far out as the band allows. band = area where both halves are REACH thick."""
    from shapely.geometry import Polygon
    x0, y0, x1, y1 = band.bounds; rmax = max(x1 - x0, y1 - y0) / 2
    for lens in LENS:
        for turn in (0, 90, 45, 135):
            for k in range(int((rmax - 6.0) / 0.25), -1, -1):
                r = 6.0 + 0.25 * k; out = []
                for L, deg in zip(lens, (turn - 90, turn + 90)):
                    t = math.radians(deg)
                    s = {"c": [center[0] + r * math.cos(t), center[1] + r * math.sin(t)], "u": [-math.sin(t), math.cos(t)], "len": L}
                    p = Polygon(rect(s, CH))
                    if band.contains(p) and (avoid is None or not avoid.intersects(p)): out.append(s)
                if len(out) == 2: return out, r
    return None, 0.0


def cutter(s, z):
    """Closed mesh (verts, faces) that cuts the slot into both halves at split height z."""
    v = []
    for dz, g in ((-DEPTH, 0.0), (-CH, 0.0), (0.0, CH), (CH, 0.0), (DEPTH, 0.0)):
        v += [(x, y, z + dz) for x, y in rect(s, g)]
    f = [(4 * k + i, 4 * k + (i + 1) % 4, 4 * k + 4 + (i + 1) % 4, 4 * k + 4 + i) for k in range(4) for i in range(4)]
    (cx, cy), (ux, uy) = s["c"], s["u"]; a = s["len"] / 2 + GAP / 2
    for base, dz, up in ((0, -DEPTH - ROOF, False), (16, DEPTH + ROOF, True)):
        n = len(v); v += [(cx - a * ux, cy - a * uy, z + dz), (cx + a * ux, cy + a * uy, z + dz)]
        fs = [(base, base + 1, n + 1, n), (base + 2, base + 3, n, n + 1), (base + 1, base + 2, n + 1), (base + 3, base, n)]
        f += fs if up else [t[::-1] for t in fs]
    return v, f


def biscuits(slots):
    """Printable biscuits (verts, faces): flat on z 0, long + short side by side, rounded corners."""
    v, f = [], []
    for k, s in enumerate(slots):
        oy, L, r = k * (BH + 5.0), s["len"], 0.8; n = len(v); ring = []
        for cx, cy, a0 in ((L / 2 - r, BH / 2 - r, 0), (r - L / 2, BH / 2 - r, 90), (r - L / 2, r - BH / 2, 180), (L / 2 - r, r - BH / 2, 270)):
            ring += [(cx + r * math.cos(math.radians(a0 + 15 * i)), oy + cy + r * math.sin(math.radians(a0 + 15 * i))) for i in range(7)]
        m = len(ring); v += [(x, y, 0.0) for x, y in ring] + [(x, y, BT) for x, y in ring]
        f += [(n + i, n + (i + 1) % m, n + m + (i + 1) % m, n + m + i) for i in range(m)]
        f += [tuple(n + i for i in range(m - 1, -1, -1)), tuple(n + m + i for i in range(m))]
    return v, f
