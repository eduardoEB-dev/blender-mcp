"""BASE step 2 (headless Blender): NPMixUp55 base (build_base_v2.py x 0.55, same plaque pocket 52.8 x 10.23 +0.15/side, 0.82 deep),
NO backing slot, + 2 foot pockets (Work/gb_feet.json, 1.5 deep, 0.15/side). Green. Never saves any blend.
"C:/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup -P G:/Blender/blender-mcp/Projects/GingerbreadTrophy/Scripts/gb_base.py
Out: STL/Base/GB_Base.stl (x centred, y centred on the base, z 0 = bottom), Work/gb_base.json (top z, body offset)."""
import bpy, bmesh, re, json, numpy as np
from mathutils import Vector, Matrix
N = "G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/build_base_v2.py"; P = "G:/Blender/blender-mcp/Projects/GingerbreadTrophy/"; K = .55
bpy.ops.wm.read_factory_settings(use_empty=True)
s = open(N, encoding="utf-8").read()
def sub(a, b):
    global s
    assert s.count(a) == 1, a; s = s.replace(a, b)
sub("LOC = Vector((-34.4607, -61.7056, -4.1859))", f"LOC = Vector((-34.4607, -61.7056, -4.1859)) * {K}")
sub("Z0, ZP, ZT = -4.1859, 2.5, 22.614", f"Z0, ZP, ZT = [v * {K} for v in (-4.1859, 2.5, 22.614)]")
sub("CH = 0.8 ", "CH = 0.5 ")
sub("CX, HF, HB, HC = 112.75, 56.0, 61.5, 58.5", f"CX, HF, HB, HC = [v * {K} for v in (112.75, 56.0, 61.5, 58.5)]")
s = re.sub(r"TOP = \[.*?\](?=   #)", f"TOP = [(CX - HF, -88.0 * {K}), (CX + HF, -88.0 * {K}), (CX + HB, -51.5 * {K}), (CX + HC, -48.0 * {K}), (CX - HC, -48.0 * {K}), (CX - HB, -51.5 * {K})]", s, count=1)
sub("OFF_BLOCK = [3.0, 11.1, 8.5, 4.0, 8.5, 11.1]", f"OFF_BLOCK = [v * {K} for v in (3.0, 11.1, 8.5, 4.0, 8.5, 11.1)]")
sub("OFF_PLINTH = [2.5, 2.5, 2.5, 1.5, 2.5, 2.5]", f"OFF_PLINTH = [v * {K} for v in (2.5, 2.5, 2.5, 1.5, 2.5, 2.5)]")
sub("POCKET = (96.3, 18.9, 4.0, 1.2)", f"POCKET = (96 * {K} + .3, 18.6 * {K} + .3, 4.0 * {K}, 0.82)")          # same plate as NPMixUp55
sub('boolean(base, solid("_tb_slot"', 'None and boolean(base, solid("_tb_slot"')                          # no backing slot
exec(compile(s, "base55", "exec"))
base.data.transform(Matrix.Translation(LOC)); base.location = (0, 0, 0)
V = np.array([v.co[:] for v in base.data.vertices]); off = Vector((CX, (V[:, 1].min() + V[:, 1].max()) / 2, Z0))
base.data.transform(Matrix.Translation(-off)); ztop = ZT - Z0
ty = [TOP[0][1] - off.y, TOP[3][1] - off.y]; yc = (ty[0] + ty[1]) / 2                       # top face y range (front, back)
F = json.load(open(P + "Work/gb_feet.json")); fb = np.vstack(F["pocket"]); fyc = (fb[:, 1].min() + fb[:, 1].max()) / 2
dy = yc - fyc                                                                              # body moved by (0, dy, ztop - depth)
for k, ring in enumerate(F["pocket"]):
    bm = bmesh.new(); r = [(x, y + dy) for x, y in ring[:-1]]
    a = [bm.verts.new((x, y, ztop - F["depth"])) for x, y in r]; b = [bm.verts.new((x, y, ztop + 2)) for x, y in r]; n = len(a)
    bm.faces.new(a[::-1]); bm.faces.new(b)
    for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new("c"); bm.to_mesh(me); bm.free()
    c = bpy.data.objects.new(f"_foot{k}", me); bpy.context.scene.collection.objects.link(c); boolean(base, c)
b = bmesh.new(); b.from_mesh(base.data); nm = sum(1 for e in b.edges if not e.is_manifold); vol = b.calc_volume(); b.free()
me = base.data; me.calc_loop_triangles(); Vv = np.array([v.co[:] for v in me.vertices]); T = np.array([t.vertices[:] for t in me.loop_triangles])
a = Vv[T]; nn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-12
rec = np.zeros(len(T), np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")])); rec["n"] = nn; rec["v"] = a.reshape(-1, 9)
open(P + "STL/Base/GB_Base.stl", "wb").write(b"\0" * 80 + np.uint32(len(T)).tobytes() + rec.tobytes())
fy = [float(fb[:, 1].min() + dy), float(fb[:, 1].max() + dy)]
json.dump(dict(ztop=ztop, body_offset=[0, dy, ztop - F["depth"]], top_y=ty, feet_y=fy, pocket_centre=list(C - off), plaque=dict(centre=list(C - off - nv * dep), rot=[[X[i], tv[i], nv[i]] for i in range(3)])), open(P + "Work/gb_base.json", "w"), indent=1)
print(f"BASE size {np.ptp(Vv, axis=0).round(2).tolist()} vol {vol:.0f} nonmanifold {nm} top z {ztop:.2f} top y {np.round(ty, 2).tolist()} feet y {np.round(fy, 2).tolist()} body dy {dy:.2f}")
