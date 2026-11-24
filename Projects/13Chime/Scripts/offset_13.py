"""2D step for split_13.py (system Python w/ shapely; Blender's Python lacks it).
In JSON:  {"outline_w": w, "thirteen": [[tri, ...] per glyph], "relief": {name: [tri, ...]}}  tri = [[x,y]*3]
Outline is inset: band lies inside each glyph's original edge, so overall size is unchanged.
Out JSON: {"fill": polys, "outline": polys, "relief": {name: polys}}  (only relief that changed)
          polys = [{"rings": [exterior, hole, ...], "tris": [[[x,y]*3], ...]}, ...]
Run: python offset_13.py in.json out.json
"""
import json
import sys

import shapely
from shapely.geometry import MultiPolygon, Polygon
from shapely.ops import unary_union

SNAP = 1e-4    # merge slivers between triangles
UNPINCH = 0.005  # opening radius: splits polys that touch at a single point (non-manifold)


def from_tris(tris):
    return unary_union([Polygon(t).buffer(SNAP, join_style="mitre") for t in tris]).buffer(-SNAP, join_style="mitre")


def to_polys(g):
    g = g.buffer(0)
    geoms = g.geoms if isinstance(g, MultiPolygon) else [g] if not g.is_empty else []
    out = []
    for p in geoms:
        if p.area < 0.01:  # drop specks
            continue
        p = shapely.set_precision(p.simplify(0.005), 1e-6)
        tris = shapely.constrained_delaunay_triangles(p)
        out.append({"rings": [list(p.exterior.coords)[:-1]] + [list(r.coords)[:-1] for r in p.interiors],
                    "tris": [list(t.exterior.coords)[:-1] for t in tris.geoms]})
    return out


def main():
    src, dst = sys.argv[1], sys.argv[2]
    d = json.load(open(src))
    w = d["outline_w"]

    glyphs = [from_tris(t) for t in d["thirteen"]]
    outer = unary_union(glyphs)
    # per glyph so each keeps its own band where the 1 and 3 meet; band wins over fill
    outline = unary_union([g.difference(g.buffer(-w, quad_segs=16)) for g in glyphs])
    outline = outline.buffer(-UNPINCH, join_style="mitre").buffer(UNPINCH, join_style="mitre")
    fill = outer.difference(outline)

    relief = {}
    for name, tris in d["relief"].items():
        r = from_tris(tris)
        if r.intersects(outer) and r.intersection(outer).area > 1e-3:
            relief[name] = to_polys(r.difference(outer))
            print(f"TRIM {name}: area {r.area:.2f} -> {r.difference(outer).area:.2f}")

    print(f"FILL area={fill.area:.2f} parts={len(to_polys(fill))}  OUTLINE area={outline.area:.2f}")
    json.dump({"fill": to_polys(fill), "outline": to_polys(outline), "relief": relief}, open(dst, "w"))


if __name__ == "__main__":
    main()
