"""Navy backing behind the ribbon (2026-12-09), system Python -> Work/backing.json (for build_backing.py in Blender).
Ribbon frame: x' (centre 0), y' up, mm. Backing = ribbon silhouette + MARGIN, filled down flat to the base top, tab into a base slot (13Chime style).
Variants: A = confined to the base top width, B = full width shifted left like the reference (overhangs the left side).
Run: python -I G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/backing.py"""
import json, os, numpy as np, shapely
from shapely import wkt
from shapely.geometry import box
from shapely.ops import unary_union
P = "G:/Blender/blender-mcp/Projects/NPMixUp"
T, MARGIN, BEV, NSTEP = 6.0, 4.0, 1.0, 6          # backing thickness, border around ribbon, front edge rounding
POCKET_D, CLR = 2.0, 0.2                           # ribbon/star indent depth, clearance
GAP = 1.0                                          # ribbon bottom above base top
TAB_L, TAB_H = 100.0, 10.0                         # tab into the base slot (slot = tab + 0.2/side)
CX, ZT = 112.75, 22.614                            # base centre x, base top z (world) = backing frame origin (build_backing_final.py)
HW_TOP = 58.5                                      # base top half-width at the backing (y -65..-71 world, narrower front edge)
SHIFT_B = -2.5                                     # variant B: ribbon/backing shifted left (reference)
sil = wkt.loads(open(P + "/Work/ribbon_silhouette.wkt").read())
miny = sil.bounds[1]; yB = miny - GAP              # base top in the ribbon frame
def tri(g):
    res = []
    for p in getattr(g, "geoms", [g]):
        if p.is_empty or p.area < 0.05 or p.geom_type != "Polygon": continue
        p = shapely.segmentize(p, 0.6); t = shapely.constrained_delaunay_triangles(p)
        res.append({"tris": [list(q.exterior.coords)[:3] for q in t.geoms],
                    "rings": [list(p.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in p.interiors]})
    return res
def steps(g, d, w):
    out = []
    for k in range(1, NSTEP + 1):
        a0, a1 = (k - 1) * np.pi / (2 * NSTEP), k * np.pi / (2 * NSTEP)
        i0 = w - w * np.cos(a0); h = d - w + w * np.sin(a1)
        q = g.buffer(-i0, join_style=1, quad_segs=4).simplify(0.01) if i0 > 1e-6 else g
        if q.is_empty or q.area < 0.05: break
        out.append({"h": round(h, 4), "polys": tri(q)})
    return out
from shapely.affinity import scale as sscale, translate
from shapely.geometry import Polygon
HS, HH, PLW = 11.1, 20.1, 2.5                       # base side lean, block height, plinth step (at the backing depth)
BASE = Polygon([(-HW_TOP, 0), (HW_TOP, 0), (HW_TOP + HS, -HH), (HW_TOP + HS + PLW, -HH), (HW_TOP + HS + PLW, -26.8),
                (-HW_TOP - HS - PLW, -26.8), (-HW_TOP - HS - PLW, -HH), (-HW_TOP - HS, -HH)])   # x-z section, z 0 = base top
NT, NS, NP = HW_TOP + 1.0, 11.25, 2.55               # notch = widest base section inside the backing depth (y -65: 59.47 / 70.69 / 73.22); HW_TOP section overlapped 0.7/side
BASE_N = Polygon([(-NT, 0), (NT, 0), (NT + NS, -HH), (NT + NS + NP, -HH), (NT + NS + NP, -26.8), (-NT - NS - NP, -26.8), (-NT - NS - NP, -HH), (-NT - NS, -HH)])
J = {"T": T, "pocket_d": POCKET_D, "tab": {"L": TAB_L, "H": TAB_H}, "variants": {}}
for name, sc in (("FINAL", 1.0),):               # ribbon already scaled 1.325 in ribbon_svg.py (S133); ribbon dropped until it would touch the base (0.5 clearance), stars >= 0.8 above top
    g = sscale(sil, sc, sc, origin=(0, 0)); m = g.intersection(box(-30 * sc, -100, 30 * sc, 100)).bounds[1]; lift = -m + 0.8
    while translate(g, 0, lift).intersection(BASE.buffer(0.5)).area > 1e-3: lift += 0.1
    g = translate(g, 0, lift)                      # ribbon frame now: z 0 = base top
    ELF = os.environ.get("ELF_SIL", "elf_world.wkt"); FOOT = os.environ.get("ELF_FOOT", ELF)   # Tripo elf: ELF_SIL=tripo_elf_sil.wkt ELF_FOOT=tripo_elf_foot.wkt BACKING_OUT=tripo_backing.json
    if os.path.exists(P + "/Work/" + ELF):                                 # elf girl (2026-12-09): same border around her, pocket too
        elf = translate(wkt.loads(open(P + "/Work/" + ELF).read()), -CX, -ZT); g_all = unary_union([g, elf])
        g_pk = unary_union([g, translate(wkt.loads(open(P + "/Work/" + FOOT).read()), -CX, -ZT)])
        print(f"ELF in backing frame {[round(v, 1) for v in elf.bounds]}")
    else: g_all = g_pk = g
    bk = g_all.buffer(MARGIN, join_style=1)
    src = g.buffer(MARGIN, join_style=1) if os.environ.get("ELF_FILL") == "0" else bk     # ELF_FILL=0: fill below the ribbon only -> elf keeps the same border all round (user 2026-12-09, boy)
    shadow = unary_union([translate(src, 0, -k) for k in np.arange(0, 40, 0.5)]).intersection(box(-HW_TOP, 0.3, HW_TOP, 200))   # fill straight down to the base top (no gaps)
    bk = unary_union([bk, shadow]).difference(BASE_N.buffer(0.3, join_style=2))   # same border all round; notched around the base, flat on top
    bk = max(getattr(bk, "geoms", [bk]), key=lambda q: q.area)
    if os.environ.get("ELF_FILL") == "0": bk = Polygon(bk.exterior)                  # no see-through holes
    if os.environ.get("CLOSE_IN"):                                           # "x0,z0,x1,z1,r" world: close narrow inlets there (hat / cloud, 2026-12-10)
        x0, z0, x1, z1, r = map(float, os.environ["CLOSE_IN"].split(",")); q = box(x0 - CX, z0 - ZT, x1 - CX, z1 - ZT); add = [p for p in getattr(bk.buffer(r).buffer(-r).difference(bk), "geoms", []) if p.intersects(q) and p.area > .5]
        bk = unary_union([bk] + [p.buffer(.02) for p in add]); bk = Polygon(max(getattr(bk, "geoms", [bk]), key=lambda p: p.area).exterior); print("closed inlets mm2", [round(p.area, 1) for p in add])
    if os.environ.get("BACKING_WKT"): open(P + "/Work/" + os.environ["BACKING_WKT"], "w").write(bk.wkt)
    pk = g_pk.buffer(CLR, join_style=1).simplify(0.01)
    tab = box(-TAB_L / 2, -TAB_H, TAB_L / 2, 0.6)
    J["variants"][name] = {"shift": 0.0, "scale": sc, "yB": -lift / sc if False else 0.0, "lift": lift, "steps": steps(bk, T, BEV), "pocket": tri(pk), "tab": tri(tab)}
    b_ = bk.bounds; print(f"BACKING {name}: ribbon x{sc} {g.bounds[2] - g.bounds[0]:.1f} wide, backing {b_[2] - b_[0]:.1f} x {b_[3] - b_[1]:.1f}, lowest {b_[1]:.1f} below base top, stars {lift + m:.1f} above")
json.dump(J, open(P + "/Work/" + os.environ.get("BACKING_OUT", "backing.json"), "w"))
print("DONE backing.json")
