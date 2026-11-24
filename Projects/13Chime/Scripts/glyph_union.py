"""2D step for build_play_nameplate.py (system Python w/ shapely): merge each glyph's contours.
Fonts like Cinzel draw letters from overlapping contours; extruded as-is they give self-intersecting,
non-manifold meshes. Here: fill = union(contours wound like the biggest one) - union(the rest).
In JSON:  {"glyphs": [[contour, ...], ...]}  contour = [[x, y], ...]
Out JSON: {"polys": polys}  (all glyphs; format of offset_13.to_polys)
Run: python glyph_union.py in.json out.json
"""
import json
import os
import sys

from shapely.geometry import LinearRing, Polygon
from shapely.ops import unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from offset_13 import to_polys  # noqa: E402


def glyph_shape(contours):
    rings = [c for c in contours if len(c) >= 3]
    if not rings:
        return Polygon()
    biggest = max(rings, key=lambda c: abs(Polygon(c).area))
    fill_ccw = LinearRing(biggest).is_ccw
    solid = [Polygon(c).buffer(0) for c in rings if LinearRing(c).is_ccw == fill_ccw]
    holes = [Polygon(c).buffer(0) for c in rings if LinearRing(c).is_ccw != fill_ccw]
    return unary_union(solid).difference(unary_union(holes))


def main():
    d = json.load(open(sys.argv[1]))
    shape = unary_union([glyph_shape(g) for g in d["glyphs"]])
    polys = to_polys(shape)
    print(f"GLYPHS {len(d['glyphs'])} -> {len(polys)} polys, area {shape.area:.2f}")
    json.dump({"polys": polys}, open(sys.argv[2], "w"))


if __name__ == "__main__":
    main()
