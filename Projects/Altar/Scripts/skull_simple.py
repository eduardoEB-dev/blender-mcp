"""Generate simple papel-picado skull SVG (style of Images/skull2.png).
All cuts are open strokes / blobs -> no floating islands, no bridges needed.
Run w/ system Python (needs shapely): python skull_simple.py [out.svg]
Units: design space 100 tall (y up), scaled at insert time. Filled = cut.
"""
import math
import os
import sys

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "Images", "PapelPicado", "Skull_simple_v1.svg")

W = 5.0                  # stroke width (~1.35 mm at 27 mm tall)
CRANIUM_C = (0, 58)      # cranium ellipse center
CRANIUM_R = (36, 40)     # rx, ry
CRANIUM_A = (-20, 200)   # arc start/end angles (deg), open at bottom
EYE_C = (15, 46)         # right eye center (mirrored)
EYE_R = (8.0, 10.5)      # spike inner/outer radius
EYE_SPIKES = 12


def stroke(pts):
    return LineString(pts).buffer(W / 2, cap_style="round", join_style="round")


def arc(c, r, a0, a1, n=60):
    return [(c[0] + r[0] * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             c[1] + r[1] * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def spiky(c, r_in, r_out, n):
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / n
        pts.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    return Polygon(pts).buffer(0.6).buffer(-0.3)   # soften tips for printing


def leaf(c, rx, ry, rot):
    return affinity.rotate(affinity.scale(Point(c).buffer(1), rx, ry), rot, origin=(c[0], c[1] - ry))


def mirror(g):
    return unary_union([g, affinity.scale(g, -1, 1, origin=(0, 0))])


def skull():
    parts = [
        stroke(arc(CRANIUM_C, CRANIUM_R, *CRANIUM_A)),                   # cranium
        mirror(stroke([(-30, 36), (-28, 29), (-15, 26)])),                # cheeks
        stroke([(-20, 18), (-20, 4), (20, 4), (20, 18)]),                 # jaw bracket
        stroke([(0, 4), (0, 11)]),                                        # teeth lines (all same height)
        mirror(stroke([(-10, 4), (-10, 11)])),
        mirror(spiky(EYE_C, *EYE_R, EYE_SPIKES)),                         # eyes
        Polygon([(-4.5, 35), (4.5, 35), (0, 27.5)]).buffer(0.8),          # nose
        leaf((0, 74), 3.0, 9.0, 0),                                       # forehead leaves
        mirror(leaf((-5, 72), 2.4, 7.0, 38)),
    ]
    return unary_union(parts)


def write_svg(g, path):
    x0, y0, x1, y1 = g.bounds
    pad = W
    w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    T = lambda c: f"{c[0] - x0 + pad:.3f} {y1 - c[1] + pad:.3f}"   # flip y (SVG y down)
    d = []
    for p in getattr(g, "geoms", [g]):
        for ring in [p.exterior] + list(p.interiors):
            cs = list(ring.coords)[:-1]
            d.append("M" + " L".join(T(c) for c in cs) + " Z")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.3f} {h:.3f}">\n'
                f'  <title>Skull_simple_v1</title>\n'
                f'  <g fill="#000000" fill-rule="evenodd">\n')
        for s in d:
            f.write(f'    <path d="{s}"/>\n')
        f.write("  </g>\n</svg>\n")
    print(f"wrote {path} ({w:.1f} x {h:.1f} units, {len(d)} rings)")


if __name__ == "__main__":
    write_svg(skull(), sys.argv[1] if len(sys.argv) > 1 else OUT)
