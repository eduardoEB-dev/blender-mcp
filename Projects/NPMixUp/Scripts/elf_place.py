"""Elf placement helper (2026-12-09), system Python: ribbon silhouette in WORLD x/z (+CLR) -> Work/elf_place.json (clip prism for build_elf_place.py).
Ribbon frame -> world = (x + 112.77, y + 18.67) (bbox match of NP3_* parts, assembly v1).
Also owns the elf placement (S, XL, ZB) -> elf_place.json (build_elf_place.py) + Work/elf_world.wkt (elf outline, world x/z; backing.py).
Run: python -I G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/elf_place.py"""
import json, numpy as np, shapely
from shapely import wkt
from shapely.affinity import translate
P = "G:/Blender/blender-mcp/Projects/NPMixUp"
DX, DZ, CLR = 112.77, 18.67, 0.3
S, XL, ZB = 1.3, 38.0, 88.0                        # elf placement (user 2026-12-09): scale x/z, world left x, world bottom z (cuffs, arms, button above ribbon)
BX, BZ = 0.2, 0.2                                  # elf SVG-mm anchor (old build min x/z) -> world (XL, ZB)
sil = translate(wkt.loads(open(P + "/Work/ribbon_silhouette.wkt").read()), DX, DZ).buffer(CLR, join_style=1)
def tri(g):
    res = []
    for p in getattr(g, "geoms", [g]):
        if p.is_empty or p.area < 0.05: continue
        p = shapely.segmentize(p, 0.6); t = shapely.constrained_delaunay_triangles(p)
        res.append({"tris": [list(q.exterior.coords)[:3] for q in t.geoms], "rings": [list(p.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in p.interiors]})
    return res
json.dump({"clip": tri(sil), "S": S, "XL": XL, "ZB": ZB}, open(P + "/Work/elf_place.json", "w")); print("CLIP", [round(v, 1) for v in sil.bounds])
elf = shapely.transform(wkt.loads(open(P + "/Work/elf_silhouette.wkt").read()), lambda xy: np.c_[XL + S * (xy[:, 0] - BX), ZB + S * (xy[:, 1] - BZ)])
open(P + "/Work/elf_world.wkt", "w").write(elf.wkt); print("ELF world", [round(v, 1) for v in elf.bounds])
