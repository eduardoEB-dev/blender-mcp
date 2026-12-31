"""PLAQUE step 2 (headless Blender, after gb_plaque_flake.py): NPMixUp55 name plate (plate + frame copied as is, 52.8 x 10.23, fits the base pocket) + generic text,
2 lines "THE GINGERBREAD MAN" / "JRES ❄ 2026" (NPMixUp55 snowflake), Arial Rounded MT Bold, same on all 18. Text z 0.81..1.42 (= NPMixUp55), A1 mini 0.2 nozzle.
"C:/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --factory-startup -P G:/Blender/blender-mcp/Projects/GingerbreadTrophy/Scripts/gb_plaque.py
Out: STL/Plaque/GB_Plaque_{Plate,Frame,Text}.stl (plate face up, centre 0,0, z 0 = bed), Renders/2026-12-14_ledge-fix/plaque_top.png"""
import bpy, bmesh, shutil, math, numpy as np
from mathutils import Matrix, Vector
P = "G:/Blender/blender-mcp/Projects/GingerbreadTrophy/"; NP = "G:/Blender/blender-mcp/Projects/NPMixUp/STL/Size55/NamePlates/NamePlate55_"
FONT = r"C:\Windows\Fonts\ARLRDBD.TTF"; L1, L2A, L2B = "THE GINGERBREAD MAN", "JRES", "2026"
Z0, Z1 = 0.81, 1.42; XW, YH, GAP = 48.9, 6.5, 0.9           # usable area inside the frame (inner 50.16 x 7.59, 0.6 margin), line gap
for k in ("Plate", "Frame"): shutil.copy(NP + k + ".stl", P + f"STL/Plaque/GB_Plaque_{k}.stl")
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def text(body, size):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = body; cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.size = size; cu.resolution_u = 8
    cu.extrude = (Z1 - Z0) / 2; o = bpy.data.objects.new("t", cu); sc.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    V = np.array([v.co[:] for v in me.vertices]); return me, V.min(0), V.max(0)
_, a, b = text("H", 1.0); cap1 = b[1] - a[1]                       # cap height per unit size
cap = (YH - GAP) / 2; sz = cap / cap1
_, a, b = text(L1, sz)
if b[0] - a[0] > XW: sz *= XW / (b[0] - a[0]); cap = sz * cap1
parts = []
def place(me, a, b, x0, ybase):
    me.transform(Matrix.Translation((x0 - a[0], ybase, (Z0 + Z1) / 2))); parts.append(me); return b[0] - a[0]
y1, y2 = GAP / 2, -GAP / 2 - cap                                    # baselines (caps sit on them)
me, a, b = text(L1, sz); w1 = b[0] - a[0]; place(me, a, b, -w1 / 2, y1)
import json; FL = json.load(open(P + "Work/gb_flake.json")); fw = FL["size"][0]          # NPMixUp55 snowflake (gb_plaque_flake.py)
ma, aa, ba = text(L2A, sz); mb, ab, bb = text(L2B, sz); sp = cap * 0.35
wa, wb = ba[0] - aa[0], bb[0] - ab[0]; w2 = wa + wb + 2 * sp + fw; x = -w2 / 2
place(ma, aa, ba, x, y2); place(mb, ab, bb, x + wa + 2 * sp + fw, y2)
cx, cy = x + wa + sp + fw / 2, y2 + cap / 2; bm = bmesh.new(); vid = {}
def vv(px, py, z):
    k = (round(px, 4), round(py, 4), z)
    if k not in vid: vid[k] = bm.verts.new((px + cx, py + cy, z))
    return vid[k]
for t in FL["tris"]:
    if (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0]) < 0: t = t[::-1]
    bm.faces.new([vv(*q, Z1) for q in t]); bm.faces.new([vv(*q, Z0) for q in t[::-1]])
for r in FL["rings"]:
    for p0, p1 in zip(r, r[1:]): bm.faces.new((vv(*p0, Z0), vv(*p1, Z0), vv(*p1, Z1), vv(*p0, Z1)))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new("flake"); bm.to_mesh(me); bm.free(); parts.append(me)
V, T, off = [], [], 0
for me in parts:
    me.calc_loop_triangles(); v = np.array([q.co[:] for q in me.vertices]); t = np.array([q.vertices[:] for q in me.loop_triangles]); V.append(v); T.append(t + off); off += len(v)
V = np.vstack(V); T = np.vstack(T); a = V[T]; nn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-12
rec = np.zeros(len(T), np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")])); rec["n"] = nn; rec["v"] = a.reshape(-1, 9)
open(P + "STL/Plaque/GB_Plaque_Text.stl", "wb").write(b"\0" * 80 + np.uint32(len(T)).tobytes() + rec.tobytes())
Tw = np.unique(a.reshape(-1, 3).round(4), axis=0, return_inverse=True)[1].reshape(-1, 3); e = np.sort(np.r_[Tw[:, [0, 1]], Tw[:, [1, 2]], Tw[:, [2, 0]]], 1); _, c = np.unique(e, axis=0, return_counts=True)
print(f"PLAQUE text cap {cap:.2f} line1 {w1:.2f} line2 {w2:.2f} bounds {V.min(0).round(2).tolist()} {V.max(0).round(2).tolist()} tris {len(T)} open_edges {int((c != 2).sum())}")
# preview (top view)
cols = {"Plate": (0.95, 0.90, 0.75), "Frame": (0.80, 0.05, 0.04), "Text": (0.04, 0.26, 0.09)}
for k, col in cols.items():
    bpy.ops.wm.stl_import(filepath=P + f"STL/Plaque/GB_Plaque_{k}.stl"); bpy.context.selected_objects[0].color = (*col, 1)
sc.render.engine = "BLENDER_WORKBENCH"; sc.render.resolution_x, sc.render.resolution_y = 1600, 340
sc.display.shading.color_type = "OBJECT"; sc.display.shading.light = "STUDIO"; sc.world = bpy.data.worlds.new("w"); sc.world.color = (1, 1, 1)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = 54; cam.location = (0, 0, 50)
sc.render.filepath = P + "Renders/2026-12-14_ledge-fix/plaque_top.png"; bpy.ops.render.render(write_still=True); print("PLAQUE DONE")
