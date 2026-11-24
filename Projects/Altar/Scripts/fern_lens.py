"""Fern_v1.svg -> Fern_lens.svg: same layout (stem + leaf positions/angles/taper), leaves redrawn as
pointed lens shapes (thin at base + tip, widest mid), bigger. Output SVG in mm (viewBox units = mm),
fern scaled to HEIGHT. Filled = cut. Run w/ system Python (shapely):  python fern_lens.py
Used by papel_profile.py REPLACE (mode "fill", fit "native").
"""
import math
import os

from shapely import affinity
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

import papel_profile as pp

ALTAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ALTAR, "Images", "PapelPicado", "Fern_v1.svg")
OUT = os.path.join(ALTAR, "Images", "PapelPicado", "Fern_lens.svg")

HEIGHT = 19.5          # mm, source fern height (stem + leaves) before leaf growth
LEAF_SCALE = 1.25      # leaf length x
LEAF_W_RATIO = 0.36    # max width / length
LEAF_W = (0.9, 1.6)    # max width clamp (mm)
LEAF_SINK = 0.35       # leaf base starts this far inside stem (joint width)
LEAF_POW = 0.8         # profile sharpness: half-width = W/2 * sin(pi t)^POW
STEM_W = 0.75          # stem width (mm)
SEGS = 40


def lens(base, tip, w):
    """Pointed leaf from base to tip, max width w at middle."""
    L = math.dist(base, tip)
    ux, uz = (tip[0] - base[0]) / L, (tip[1] - base[1]) / L
    nx, nz = -uz, ux
    left, right = [], []
    for i in range(SEGS + 1):
        t = i / SEGS
        h = w / 2 * math.sin(math.pi * t) ** LEAF_POW
        cx, cz = base[0] + ux * L * t, base[1] + uz * L * t
        left.append((cx + nx * h, cz + nz * h))
        right.append((cx - nx * h, cz - nz * h))
    return Polygon(left + right[::-1][1:-1]).buffer(0)


def build():
    g, _, _ = pp.svg_solid(SRC, 0, 0, h=1.0)
    b = g.bounds
    g = affinity.scale(g, HEIGHT / (b[3] - b[1]), HEIGHT / (b[3] - b[1]), origin=(b[0], b[1]))
    pieces = pp.parts_any(g)
    # stem = longest piece (min rotated rect long side)
    def long_side(p):
        c = list(p.minimum_rotated_rectangle.exterior.coords)
        return max(math.dist(c[0], c[1]), math.dist(c[1], c[2]))
    stem = max(pieces, key=long_side)
    leaves = [p for p in pieces if p is not stem]
    stem_line = stem  # thin polygon; distance reference
    out = [stem.buffer(0).buffer(STEM_W / 2 - 0.075)]   # raw stem ~0.15 wide -> STEM_W
    for p in leaves:
        c = list(p.minimum_rotated_rectangle.exterior.coords)[:4]
        e = [(c[0], c[1]), (c[1], c[2])]
        a, b2 = max(e, key=lambda s: math.dist(*s))
        # long axis through rect centre
        (x0, z0), (x1, z1) = c[0], c[2]
        mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
        L = math.dist(a, b2)
        ux, uz = (b2[0] - a[0]) / L, (b2[1] - a[1]) / L
        p0 = (mx - ux * L / 2, mz - uz * L / 2)
        p1 = (mx + ux * L / 2, mz + uz * L / 2)
        base, tip = (p0, p1) if stem_line.distance(LineString([p0, p0])) <= stem_line.distance(LineString([p1, p1])) else (p1, p0)
        L2 = L * LEAF_SCALE
        ux, uz = (tip[0] - base[0]) / L, (tip[1] - base[1]) / L
        base2 = (base[0] - ux * LEAF_SINK, base[1] - uz * LEAF_SINK)
        tip2 = (base[0] + ux * L2, base[1] + uz * L2)
        w = min(max(L2 * LEAF_W_RATIO, LEAF_W[0]), LEAF_W[1])
        out.append(lens(base2, tip2, w))
    fern = unary_union(out)
    print(f"{len(leaves)} leaves, fern {fern.bounds[2] - fern.bounds[0]:.2f} x {fern.bounds[3] - fern.bounds[1]:.2f} mm")
    return fern


def write_svg(g, path):
    x0, z0, x1, z1 = g.bounds
    w, h = x1 - x0, z1 - z0
    T = lambda c: f"{c[0] - x0:.4f},{z1 - c[1]:.4f}"
    with open(path, "w", encoding="utf-8") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.3f}mm" height="{h:.3f}mm" '
                f'viewBox="0 0 {w:.4f} {h:.4f}">\n  <title>Fern lens leaves (mm)</title>\n  <g fill="#000000" fill-rule="evenodd">\n')
        for p in pp.parts_any(g):
            for ring in [p.exterior] + list(p.interiors):
                f.write('    <path d="M' + " L".join(T(c) for c in list(ring.coords)[:-1]) + ' Z"/>\n')
        f.write("  </g>\n</svg>\n")
    print(f"wrote {path}")


if __name__ == "__main__":
    write_svg(build(), OUT)
