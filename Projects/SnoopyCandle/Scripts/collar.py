# Remix step 8: separate collar (user: cut collar at its bottom line z 87.4 / top line z 98.2, new collar rounded all round,
# connects head + body, prints flat, own color + own STL; glue = small square pockets + loose cube keys, no big peg).
# Splits figure: body "Remix" (z < 87.4), head "RemixHead" (z > 98.2) -> also fixes 190 > 180 printer limit.
#  collar: per-angle profile from measured body top / neck sections (+LIP), bead bulge sqrt(sin) -> tangent into flat faces
#  pockets (MANIFOLD boolean): 2 per joint face at x ±POCKET_X; keys = cubes w/ clearance.
import bmesh, math, os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
MAIN = r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Blender\SnoopyCandle.blend"
STL = r"D:\Blender\blender-mcp\Projects\SnoopyCandle\STL"
assert os.path.normcase(bpy.data.filepath) == os.path.normcase(MAIN)
Z_BOT, Z_TOP = 87.4, 98.2
LIP, BULGE = 0.6, 2.0                # collar edge overhang past body/neck section; bead bulge at mid height
NTH, NZ = 360, 40
POCKET, POCKET_D, POCKET_X = 6.0, 3.0, 9.0
KEY_CLR = 0.15                       # per side (xy); key height = 2*depth - 2*0.1
o = bpy.data.objects["Remix"]
if o.mode != 'OBJECT':
    bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.wm.save_as_mainfile(filepath=MAIN.replace(".blend", "_precollar.blend"), copy=True)
for n in ("RemixHead", "Collar", "GlueKey1", "GlueKey2", "GlueKey3", "GlueKey4"):
    clear_obj(n)

# sections (outer surface radius vs angle, cast inward from outside)
bm = bmesh.new(); bm.from_mesh(o.data); bvh = BVHTree.FromBMesh(bm)
th = np.linspace(0, 2 * math.pi, NTH, endpoint=False)
def section(z):
    r = []
    for a in th:
        d = Vector((math.cos(a), math.sin(a), 0)); h = bvh.ray_cast(Vector((0, 0, z)) + d * 120, -d)
        r.append((h[0] - Vector((0, 0, z))).length)
    r = np.array(r)
    for _ in range(6): r = (np.roll(r, 1) + 2 * r + np.roll(r, -1)) / 4
    return r
RB, RT = section(Z_BOT) + LIP, section(Z_TOP) + LIP
print("body top r", round(RB.min() - LIP, 1), round(RB.max() - LIP, 1), "neck r", round(RT.min() - LIP, 1), round(RT.max() - LIP, 1))

# split: body keeps below Z_BOT, head keeps above Z_TOP; caps filled flat
def cut(bm, z, keep_below):
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1),
                           clear_outer=keep_below, clear_inner=not keep_below)
    bnd = [e for e in bm.edges if e.is_boundary]
    res = bmesh.ops.holes_fill(bm, edges=bnd, sides=0)
    return len(res["faces"])
hb = bm.copy()
print("body caps", cut(bm, Z_BOT, True)); bm.to_mesh(o.data); bm.free()
head = o.copy(); head.data = o.data.copy(); head.name = head.data.name = "RemixHead"
for c in o.users_collection: c.objects.link(head)
print("head caps", cut(hb, Z_TOP, False)); hb.to_mesh(head.data); hb.free()

# collar
bm = bmesh.new(); rings = []
for k in range(NZ + 1):
    t = (1 - math.cos(math.pi * k / NZ)) / 2; z = Z_BOT + (Z_TOP - Z_BOT) * t
    r = RB + (RT - RB) * t + BULGE * math.sqrt(max(0.0, math.sin(math.pi * t)))
    rings.append([bm.verts.new((ri * math.cos(a), ri * math.sin(a), z)) for ri, a in zip(r, th)])
for r0, r1 in zip(rings, rings[1:]):
    for j in range(NTH):
        bm.faces.new((r0[j], r0[(j + 1) % NTH], r1[(j + 1) % NTH], r1[j]))
bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("Collar"); bm.to_mesh(me); bm.free()
collar = bpy.data.objects.new("Collar", me); link(collar, "Parts", "black")

# pockets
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
for ob, zf, up in ((o, Z_BOT, False), (head, Z_TOP, True), (collar, Z_BOT, True), (collar, Z_TOP, False)):
    v0 = vol(ob)
    for c in pocket_cutters(zf, up): diff(ob, c)
    print(ob.name, "pockets @", zf, "vol", v0, "->", vol(ob), "expect -", round(2 * POCKET * POCKET * POCKET_D))

# keys (assembled in place)
kw, kh = POCKET - 2 * KEY_CLR, 2 * POCKET_D - 0.2
keys = []
for i, (zf, sx) in enumerate(((Z_BOT, -1), (Z_BOT, 1), (Z_TOP, -1), (Z_TOP, 1))):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * POCKET_X, 0, zf))
    k = bpy.context.active_object; k.name = k.data.name = f"GlueKey{i + 1}"; k.scale = (kw, kw, kh)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for c in k.users_collection: c.objects.unlink(k)
    link(k, "Parts", "white"); keys.append(k)

# STLs: collar + one key
os.makedirs(STL, exist_ok=True)
def export(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objs: ob.hide_set(False); ob.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.wm.stl_export(filepath=os.path.join(STL, name), export_selected_objects=True, apply_modifiers=True)
export([collar], "Collar.stl"); export([keys[0]], "GlueKey_x4.stl")
bpy.ops.object.select_all(action='DESELECT')
for ob in (o, head, collar):
    P = np.array([v.co[:] for v in ob.data.vertices])
    print(ob.name, "bbox", P.min(0).round(1), P.max(0).round(1), "vol/nm", vol(ob))
