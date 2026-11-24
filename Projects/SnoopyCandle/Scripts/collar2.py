# Remix step 8b: rebuild Collar to old collar's size (user: mark old diameter/circumference, same height, look like a collar).
# Old collar outline sampled from backup (_precollar.blend Remix, z 88.5-97.5 max radius per angle) = target mid radius;
# edges still = body top / neck section + LIP (covers joints). Pockets + STL redone.
import bmesh, math, os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
exec(open(r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\collar.py", encoding="utf-8").read().split("o = bpy.data")[0])  # params
BULGE_MIN = 1.2                      # min bead bulge (rounded look)
PLAN_SMOOTH = 80                     # [1 2 1] passes on edge outlines: body top squarish -> corner ridges otherwise
os.makedirs(STL, exist_ok=True)
def pocket_cutters(z_face, up):
    cs = []
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * POCKET_X, 0, z_face + (POCKET_D / 2 - 0.5 if up else -POCKET_D / 2 + 0.5)))
        c = bpy.context.active_object; c.scale = (POCKET, POCKET, POCKET_D + 1)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); cs.append(c)
    return cs
def diff(target, cutter):
    m = target.modifiers.new("b", 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = cutter; m.solver = 'MANIFOLD'
    bpy.context.view_layer.objects.active = target; bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(cutter, do_unlink=True)
def vol(ob):
    b = bmesh.new(); b.from_mesh(ob.data); v = b.calc_volume(signed=True)
    nm = sum(1 for e in b.edges if not e.is_manifold); b.free(); return round(v), nm
def export(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objs: ob.hide_set(False); ob.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.wm.stl_export(filepath=os.path.join(STL, name), export_selected_objects=True, apply_modifiers=True)
o = bpy.data.objects["Remix"]; head = bpy.data.objects["RemixHead"]
for n in ("Collar", "OldRemix"): clear_obj(n)
with bpy.data.libraries.load(MAIN.replace(".blend", "_precollar.blend")) as (src, dst):
    dst.objects = ["Remix"]
old_ob = dst.objects[0]; old_me = old_ob.data
bm = bmesh.new(); bm.from_mesh(old_me); bvh_old = BVHTree.FromBMesh(bm); bm.free()
bpy.data.objects.remove(old_ob); bpy.data.meshes.remove(old_me)
th = np.linspace(0, 2 * math.pi, NTH, endpoint=False)
def sect(bvh, z):
    r = []
    for a in th:
        d = Vector((math.cos(a), math.sin(a), 0)); h = bvh.ray_cast(Vector((0, 0, z)) + d * 120, -d)
        r.append((h[0] - Vector((0, 0, z))).length)
    return np.array(r)
def smooth(r, n=6):
    for _ in range(n): r = (np.roll(r, 1) + 2 * r + np.roll(r, -1)) / 4
    return r
old = smooth(np.max([sect(bvh_old, z) for z in np.arange(88.5, 97.6, 0.5)], axis=0), PLAN_SMOOTH)
def circ(r): return float(np.sum(np.hypot(r * np.cos(th) - np.roll(r * np.cos(th), -1), r * np.sin(th) - np.roll(r * np.sin(th), -1))))
def dims(r): return round(2 * max(r[0], r[NTH // 2]), 1), round(r[NTH // 4] + r[3 * NTH // 4], 1)  # x / y diameter
# edge sections from the cut caps (current body top / head bottom)
bm = bmesh.new(); bm.from_mesh(o.data); bvh_b = BVHTree.FromBMesh(bm); bm.free()
bm = bmesh.new(); bm.from_mesh(head.data); bvh_h = BVHTree.FromBMesh(bm); bm.free()
RB0, RT0 = sect(bvh_b, Z_BOT - 0.05), sect(bvh_h, Z_TOP + 0.05)
RB = np.maximum(smooth(RB0, PLAN_SMOOTH), smooth(RB0)) + LIP; RT = np.maximum(smooth(RT0, PLAN_SMOOTH), smooth(RT0)) + LIP   # smooth but never inside section
RB = smooth(RB, 20); RT = smooth(RT, 20)
bul = np.maximum(old - (RB + RT) / 2, BULGE_MIN)

bm = bmesh.new(); rings = []
for k in range(NZ + 1):
    t = (1 - math.cos(math.pi * k / NZ)) / 2; z = Z_BOT + (Z_TOP - Z_BOT) * t
    r = RB + (RT - RB) * t + bul * math.sqrt(max(0.0, math.sin(math.pi * t)))
    rings.append([bm.verts.new((ri * math.cos(a), ri * math.sin(a), z)) for ri, a in zip(r, th)])
for r0, r1 in zip(rings, rings[1:]):
    for j in range(NTH): bm.faces.new((r0[j], r0[(j + 1) % NTH], r1[(j + 1) % NTH], r1[j]))
bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("Collar"); bm.to_mesh(me); bm.free()
collar = bpy.data.objects.new("Collar", me); link(collar, "Parts", "black")
for c in pocket_cutters(Z_BOT, True) + []: diff(collar, c)
for c in pocket_cutters(Z_TOP, False): diff(collar, c)
P = np.array([v.co[:] for v in me.vertices]); bmn = bmesh.new(); bmn.from_mesh(me)
newmax = np.max([np.hypot(P[:, 0], P[:, 1])]) 
rn = sect(BVHTree.FromBMesh(bmn), (Z_BOT + Z_TOP) / 2); bmn.free()
print("OLD collar: dia x/y", dims(old), "circ", round(circ(old), 1), "height", round(Z_TOP - Z_BOT, 1))
print("NEW collar: dia x/y", dims(rn), "circ", round(circ(rn), 1), "height", round(P[:, 2].max() - P[:, 2].min(), 1),
      "max r", round(float(newmax), 1), "vol/nm", vol(collar))
print("edge body top dia x/y", dims(RB - LIP), "neck dia x/y", dims(RT - LIP))
export([collar], "Collar.stl")
bpy.ops.object.select_all(action='DESELECT')
