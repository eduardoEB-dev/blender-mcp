"""Blender half of casing_v2.py: booleans, checks, STL, renders. Called by it, not by hand."""
import bpy, bmesh, json, math, os, sys
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
J = json.load(open(sys.argv[sys.argv.index("--") + 1])); OUT, S = J["out"], J["style"]
bpy.ops.wm.read_factory_settings(use_empty=True); scn = bpy.context.scene
def obj(name, d):
    me = bpy.data.meshes.new(name); me.from_pydata(d["v"], [], d["f"]); bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    nm = sum(not e.is_manifold for e in bm.edges); print(f"@@ solid {name}: nonmanifold {nm} vol {bm.calc_volume():.0f}")
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); scn.collection.objects.link(o); return o
cas = obj("Casing v2", J["body"])
for k, d in J["cutters"].items():
    c = obj(k, d); m = cas.modifiers.new(k, 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'MANIFOLD'; m.object = c
    with bpy.context.temp_override(object=cas, active_object=cas): bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(c)
bm = bmesh.new(); bm.from_mesh(cas.data); bmesh.ops.triangulate(bm, faces=bm.faces)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces)
nm = sum(not e.is_manifold for e in bm.edges); vol = bm.calc_volume(signed=True); seen = set(); sh = 0
for v in bm.verts:
    if v in seen: continue
    sh += 1; st = [v]; seen.add(v)
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in seen: seen.add(y); st.append(y)
bm.to_mesh(cas.data); bm.free(); P = np.array([v.co[:] for v in cas.data.vertices])
print(f"@@ CASING {S}: tris {len(cas.data.polygons)} nonmanifold {nm} shells {sh} vol {vol:.0f} mm3 bbox {P.min(0).round(3)} {P.max(0).round(3)}")
bpy.ops.object.select_all(action='DESELECT'); cas.select_set(True); bpy.context.view_layer.objects.active = cas
bpy.ops.wm.stl_export(filepath=os.path.join(OUT, "casing_v2.stl"), export_selected_objects=True)
# ---- checks
T = BVHTree.FromObject(cas, bpy.context.evaluated_depsgraph_get())
def thick(p, d):       # wall met first from p along d: (distance to it, thickness)
    d = Vector(d); a = T.ray_cast(Vector(p), d)
    if a[0] is None: return None, None
    b = T.ray_cast(a[0] + d * 1e-4, d); return a[3], (b[3] if b[0] else None)
for x in (0, 10, 17): print(f"@@ plate at x {x}: " + " ".join(f"y{y} {thick((x+.001, y+.001, -1), (0,0,1))[1]:.2f}" for y in (-25, -20, -13.6, 0, 13.6, 20)))
print("@@ side wall z-1: " + " ".join(f"y{y} {thick((0.001, y+.001, -1), (1,0,0))[1]:.2f}" for y in (-25.4, -24, -20, -10, 0, 10, 18)))
print("@@ mouth half width: " + " ".join(f"y{y} {thick((0.001, y+.001, -1), (1,0,0))[0]:.2f}" for y in (-25.4, -24, -23, -21, -20, -18, 0)))
# local thickness: from every face centre straight in along -normal; report the thin ones that are walls (opposite face roughly parallel)
low = []; ov = 0.0
for f in cas.data.polygons:
    n = f.normal; h = T.ray_cast(f.center - n * 1e-3, -n)
    if h[0] and n.dot(h[1]) < -0.8 and f.area > 1e-3: low.append((h[3], tuple(round(c, 1) for c in f.center)))
    if n.z < 0: pass
    if n.z > 0.7072 and f.center.z < 12.9: ov += f.area        # printed top plate down: these face the bed
low.sort(); print(f"@@ min wall (parallel faces) {low[0][0]:.2f} at {low[0][1]}; overhang >45deg {ov:.0f} mm2")
print("@@ thinnest: " + " | ".join(f"{t:.2f} {c}" for t, c in low[:4]))
print("@@ scoop arm at z-12.9: " + " ".join(f"y{y} {thick((0.001, y+.001, -9.0 if y == -3 else -12.5), (1,0,0))[1] or 0:.2f}" for y in (-25.4, -25, -24, -22, -20, -15, -3)))
info = {"source": "own design (casing_v2.py), no v1 geometry", "style": J["style_name"], "bbox_min": P.min(0).round(3).tolist(), "bbox_max": P.max(0).round(3).tolist(), "top_z": J["top_z"],
        "open_end": "-Y", "thumb_hole": {"center": J["thumb_center"], "axis": [0.0, 1.0, 0.0]}, "scoops_built_in": True, "nonmanifold_edges": nm, "faces": len(cas.data.polygons)}
json.dump(info, open(os.path.join(OUT, "casing_v2.json"), "w"), indent=1)
# bottle stand-ins (body only): cavity size and 0.3 smaller; overlap with the casing when seated and while pulled out through the mouth
def overlap(o, dy):
    c = o.copy(); c.data = o.data.copy(); scn.collection.objects.link(c); c.location.y = dy; m = c.modifiers.new("i", 'BOOLEAN'); m.operation = 'INTERSECT'; m.solver = 'MANIFOLD'; m.object = cas
    ev = c.evaluated_get(bpy.context.evaluated_depsgraph_get()); b = bmesh.new(); b.from_mesh(ev.data); v = abs(b.calc_volume()) if b.faces else 0; b.free(); bpy.data.objects.remove(c); return v
for k in ("bottle", "bottle03"):
    o = obj(k + "_t", J[k]); near = [T.find_nearest(v.co)[3] for v in o.data.vertices]
    print(f"@@ stand-in {k}: min gap seated {min(near):.2f}, overlap mm3 seated {overlap(o, 0):.1f}, pulled " + " ".join(f"{d}mm {overlap(o, -d):.0f}" for d in (1, 2, 4, 6, 10))); bpy.data.objects.remove(o)
# ---- renders
def mat(o, hx, a=1):
    m = bpy.data.materials.new(o.name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = [(int(hx[i:i+2], 16) / 255) ** 2.2 for i in (0, 2, 4)] + [1]; b.inputs["Roughness"].default_value = 0.5; o.data.materials.clear(); o.data.materials.append(m)
mat(cas, {"A": "5B8FD0", "B": "D0703C", "C": "3FA08A"}[S])
bot = obj("Bottle", J["bottle"]); mat(bot, "DCEBF0"); bot.data.polygons.foreach_set("use_smooth", [True] * len(bot.data.polygons))
bpy.ops.mesh.primitive_cylinder_add(radius=10, depth=6, location=(0, -21, -1), rotation=(math.pi/2, 0, 0), vertices=96); neck = bpy.context.object; mat(neck, "DCEBF0")
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -31.5, -1)); cap = bpy.context.object; cap.scale = (34, 13, 19); bpy.ops.object.transform_apply(scale=True)
bv = cap.modifiers.new("b", 'BEVEL'); bv.width = 4; bv.segments = 6; mat(cap, "D8B26A")
w = bpy.data.worlds.new("w"); scn.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.55
scn.render.engine = 'CYCLES'; scn.cycles.samples = 48; scn.cycles.use_denoising = True; scn.view_settings.view_transform = 'Standard'
scn.render.resolution_x = scn.render.resolution_y = 700
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); scn.collection.objects.link(cam); scn.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_end = 2000
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')); scn.collection.objects.link(sun); sun.data.energy = 2.6; sun.data.angle = 0.25
def shot(fn, d, up, scale, bottle, ctr=(0, 0, 0)):
    for o in (bot, neck, cap): o.hide_render = not bottle
    zc = -Vector(d).normalized(); u = Vector(up); yc = (u - u.dot(zc) * zc).normalized(); xc = yc.cross(zc)
    R = Matrix((xc, yc, zc)).transposed(); cam.matrix_world = Matrix.Translation(Vector(ctr) + zc * 300) @ R.to_4x4()
    ld = (R @ Vector((-0.5, 0.7, 0.8))).normalized(); sun.rotation_euler = ld.to_track_quat('Z', 'Y').to_euler()
    cam.data.ortho_scale = scale; scn.render.filepath = os.path.join(OUT, "Renders", "2026-12-25_casing-v2", f"{fn}.png"); bpy.ops.render.render(write_still=True)
up = (0, 1, 0)       # cap down
shot("1_back", (0, 0, 1), up, 62, False); shot("2_angle_top", (-0.6, -0.75, 0.75), up, 72, False)
shot("3_angle_mouth", (-0.55, 0.8, 0.7), (0, 0, -1), 68, False); shot("4_side", (-1, 0, 0), up, 62, False)
shot("5_bottle", (-0.45, -0.3, 1), up, 82, True, (0, -6, 0))
for o in (bot, neck, cap): o.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "casing_v2.blend"))
