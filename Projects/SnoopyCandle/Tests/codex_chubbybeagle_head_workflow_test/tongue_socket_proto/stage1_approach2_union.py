"""Stage 1 on the prototype only: remove defective chin geometry inside a socket box.
L = Exact INTERSECT(core, box, self-intersection) -> winding-number resolution of slivers/sheets/fins (box only)
O = Exact DIFFERENCE(core, box) without self -> everything outside the box, untouched
Caps removed, O+L stitched by merge on the box walls, tiny wall holes filled. Saves S1 object + checkpoint."""
import bpy, bmesh, json, sys, time, shutil, hashlib
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
here = Path(__file__).parent
assert Path(bpy.data.filepath).name == "ChubbyBeagleTongueSocket_proto.blend"
AX = np.array([462.9, -8.35, 0.0])
LO = AX + [-20, -75, 157]; HI = AX + [20, -26, 193]
sc = bpy.context.scene
src = bpy.data.objects["S0_Core_original"]
log = {}

def dup(name):
    o = src.copy(); o.data = src.data.copy(); o.name = name; o.data.name = name; sc.collection.objects.link(o); return o
def box():
    me = bpy.data.meshes.new("cutbox"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector([LO[i] if v.co[i] < 0 else HI[i] for i in range(3)])
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("cutbox", me); sc.collection.objects.link(o); return o
def boolean(ob, op, operand, use_self):
    m = ob.modifiers.new("b", "BOOLEAN"); m.operation = op; m.object = operand; m.solver = "EXACT"
    m.use_self = use_self; m.use_hole_tolerant = False
    bpy.context.view_layer.objects.active = ob
    with bpy.context.temp_override(object=ob, active_object=ob):
        bpy.ops.object.modifier_apply(modifier=m.name)
def strip_caps(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    cap = []
    for f in bm.faces:
        c = np.array([v.co[:] for v in f.verts])
        for ax in range(3):
            for val in (LO[ax], HI[ax]):
                if np.all(np.abs(c[:, ax] - val) < 1e-4): cap.append(f); break
            else: continue
            break
    n = len(cap); bmesh.ops.delete(bm, geom=cap, context="FACES"); bm.to_mesh(ob.data); bm.free(); return n

bx = box(); bx.hide_set(True)
# Approach 2: Exact self-UNION (with a far-away dummy cube) removes interior sheets/fins by winding; keep in-box part only.
far = bpy.data.objects.new("far", bpy.data.meshes.new("far")); _b = bmesh.new(); bmesh.ops.create_cube(_b, size=1.0)
bmesh.ops.translate(_b, verts=_b.verts, vec=Vector((0, 0, -5000))); _b.to_mesh(far.data); _b.free(); sc.collection.objects.link(far)
t = time.perf_counter(); L = dup("S1_local_L"); boolean(L, "UNION", far, True); log["L_exact_s"] = round(time.perf_counter() - t, 1)
bmL = bmesh.new(); bmL.from_mesh(L.data)
for ax in range(3):
    for val in (LO[ax], HI[ax]):
        no = Vector([1.0 if i == ax else 0.0 for i in range(3)]); co_ = Vector([val if i == ax else 0.0 for i in range(3)])
        bmesh.ops.bisect_plane(bmL, geom=bmL.verts[:] + bmL.edges[:] + bmL.faces[:], plane_co=co_, plane_no=no, dist=1e-7)
outer = [f for f in bmL.faces if not all(LO[i] < f.calc_center_median()[i] < HI[i] for i in range(3))]
bmesh.ops.delete(bmL, geom=outer, context="FACES"); bmL.to_mesh(L.data); bmL.free()
bpy.data.objects.remove(far, do_unlink=True)
O = dup("S1_outside_O")
bmO = bmesh.new(); bmO.from_mesh(O.data)
for ax in range(3):
    for val in (LO[ax], HI[ax]):
        no = Vector([1.0 if i == ax else 0.0 for i in range(3)]); co_ = Vector([val if i == ax else 0.0 for i in range(3)])
        bmesh.ops.bisect_plane(bmO, geom=bmO.verts[:] + bmO.edges[:] + bmO.faces[:], plane_co=co_, plane_no=no, dist=1e-7)
inner = [f for f in bmO.faces if all(LO[i] < f.calc_center_median()[i] < HI[i] for i in range(3))]
log["O_faces_deleted_in_box"] = len(inner)
bmesh.ops.delete(bmO, geom=inner, context="FACES"); bmO.to_mesh(O.data); bmO.free()
log["L_caps_removed"] = 0
log["L_faces"] = len(L.data.polygons); log["O_faces"] = len(O.data.polygons)

# join + merge on walls
S1 = dup("S1_Core_cleaned"); bm = bmesh.new()
for ob in (O, L):
    tmp = bmesh.new(); tmp.from_mesh(ob.data); tmp.transform(ob.matrix_world.inverted() @ ob.matrix_world)
    me = bpy.data.meshes.new("t"); tmp.to_mesh(me); tmp.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
def on_wall(co):
    return any(abs(co[a] - LO[a]) < 2e-4 or abs(co[a] - HI[a]) < 2e-4 for a in range(3))
wall = [v for v in bm.verts if on_wall(v.co)]
bmesh.ops.remove_doubles(bm, verts=wall, dist=2e-4)
def open_edges(b): return [e for e in b.edges if len(e.link_faces) == 1]
def over_edges(b): return [e for e in b.edges if len(e.link_faces) > 2]
log["after_merge_boundary_edges"] = len(open_edges(bm)); log["after_merge_overfull_edges"] = len(over_edges(bm))
# fill only small holes (sub-mm wall-crossing gaps)
res = bmesh.ops.holes_fill(bm, edges=open_edges(bm), sides=24)
bmesh.ops.triangulate(bm, faces=res["faces"])
log["holes_filled_faces"] = len(res["faces"])
log["final_boundary_edges"] = len(open_edges(bm)); log["final_overfull_edges"] = len(over_edges(bm))
log["loose_parts"] = None
bm.to_mesh(S1.data); bm.free()
# shape check: every S1 vertex inside the box must lie on the original surface
ov = np.array([v.co[:] for v in src.data.vertices]); src.data.calc_loop_triangles()
bo = BVHTree.FromPolygons([tuple(x) for x in ov], [t.vertices[:] for t in src.data.loop_triangles], all_triangles=True)
sv = np.array([v.co[:] for v in S1.data.vertices])
inb = ((sv > LO - 1e-3) & (sv < HI + 1e-3)).all(1)
dev = np.array([bo.find_nearest(Vector(p))[3] for p in sv[inb]])
log["box_verts"] = int(inb.sum()); log["box_dev_to_original_max_mm"] = float(dev.max()); log["box_dev_p999"] = float(np.percentile(dev, 99.9))
outside = sv[~inb]
log["outside_verts"] = int(len(outside))
# area accounting inside box
def area_in_box(me):
    me.calc_loop_triangles(); v = np.array([x.co[:] for x in me.vertices]); t = np.array([x.vertices[:] for x in me.loop_triangles])
    c = v[t].mean(1); m = ((c > LO) & (c < HI)).all(1)
    return float((np.linalg.norm(np.cross(v[t][:, 1] - v[t][:, 0], v[t][:, 2] - v[t][:, 0]), axis=1) / 2)[m].sum()), int(m.sum())
log["orig_area_tris_in_box"] = area_in_box(src.data); log["S1_area_tris_in_box"] = area_in_box(S1.data)
for o in (L, O, bx): bpy.data.objects.remove(o, do_unlink=True)
src.hide_set(True); bpy.data.orphans_purge()
bpy.ops.wm.save_mainfile()
shutil.copy(bpy.data.filepath, here / "checkpoints" / "S1_cleaned.blend")
(here / "stage1_clean.json").write_text(json.dumps(log, indent=1))
print("@@DONE@@", json.dumps(log), flush=True)
