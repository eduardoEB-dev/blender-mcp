# Rebuild a cut eye/brow from uncut skin without touching the head. Globals: NAME, SIDE, JSON, REF_NPZ, DRY.
import numpy as np, json
src = open("D:/Blender/blender-mcp/Projects/SnoopyDrDoom/Scripts/knight_eye_cut.py", encoding="utf-8").read()
exec(src.split('kw = bpy.data.objects["Knight_Work"]')[0], globals())
d = np.load(REF_NPZ); V = d["v"]; F = d["f"]
cen0 = np.array(P3(cu, cv, -1.0)); near = np.linalg.norm(V - cen0, axis=1) < RBALL + 3
Fl = F[near[F].all(1)]; ids = np.unique(Fl); mp = -np.ones(len(V), int); mp[ids] = np.arange(len(ids))
so = to_obj("_eye_src", [tuple(p) for p in V[ids]], [tuple(q) for q in mp[Fl].tolist()])
PIN = J.get("inset_outline") or [tuple(p) for p in offset(OL, -INSET)]
P0 = prism("_eye_p0", [tuple(p) for p in PIN], FLOOR, TOP); LT = letter("_eye_let")
bm, s, reg, rimv, pt = patch(so); bm.free()
boolean(pt, P0, 'INTERSECT', 'MANIFOLD'); print(" part", len(pt.data.polygons), health(pt))
boolean(pt, LT, 'DIFFERENCE', 'MANIFOLD'); print(" lettered", len(pt.data.polygons), [round(x, 2) for x in pt.dimensions], health(pt))
A = np.zeros(len(pt.data.vertices) * 3); pt.data.vertices.foreach_get('co', A); h = (A.reshape(-1, 3) - c0) @ ax
print(" h range", round(h.min(), 3), round(h.max(), 3), "floor", round(FLOOR, 3))
if health(pt) != (0, 0) or h.min() < FLOOR - 1e-3:
    raise ValueError("bad part")
if not DRY:
    o = bpy.data.objects[NAME]; old = o.data; o.data = pt.data.copy(); o.data.name = NAME; bpy.data.meshes.remove(old)
for x in (pt, so, P0, LT):
    drop(x)
print("done", "DRY" if DRY else "APPLIED")
