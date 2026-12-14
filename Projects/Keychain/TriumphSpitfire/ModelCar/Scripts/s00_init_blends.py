"""Spitfire ModelCar init (headless). Never touches the GLB.
Run: blender -b --factory-startup --python s00_init_blends.py -- <ModelCar dir> [--front-sign -1|+1] [--render-only]
Pass 1 (--render-only): import GLB, render side+top views of raw import -> Renders/2026-12-14_init/.
Pass 2: build Blender/Spitfire_Source.blend (SRC raw + MASTER_240) and Blender/Spitfire_Work_v001.blend (WORK copy).
Frame: 1 BU = 1 mm, Z up, ground z=0 (mesh min), centerline x=0, bbox-mid y=0, car FRONT = -Y.
"""
import bpy, sys, os, json, hashlib
from mathutils import Matrix, Vector
argv = sys.argv[sys.argv.index("--") + 1:]
ROOT = argv[0]
front_sign = -1
if "--front-sign" in argv:
    front_sign = int(argv[argv.index("--front-sign") + 1])
render_only = "--render-only" in argv
if not render_only and "--force" not in argv:
    for fn in ("Spitfire_Source.blend", "Spitfire_Work_v001.blend"):
        if os.path.exists(os.path.join(ROOT, "Blender", fn)):
            sys.exit(f"REFUSED: {fn} exists (pass --force to overwrite)")
GLB = os.path.join(ROOT, "GLB", "Spitfire v1.glb")
TARGET_L = 240.0
REN = os.path.join(ROOT, "Renders", "2026-12-14_init")

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""): h.update(c)
    return h.hexdigest()

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
h0 = sha(GLB)
bpy.ops.import_scene.gltf(filepath=GLB)
src = [o for o in sc.objects if o.type == 'MESH'][0]
for o in list(sc.objects):
    if o is not src and o.type != 'MESH': bpy.data.objects.remove(o)
src.parent = None
src.matrix_world = Matrix.Identity(4) @ src.matrix_world
me = src.data
import numpy as np
co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
mw = np.array(src.matrix_world)
cw = co @ mw[:3, :3].T + mw[:3, 3]
mn, mx = cw.min(0), cw.max(0)
info = {"glb_sha256": h0, "verts": len(me.vertices), "tris": sum(len(p.vertices) - 2 for p in me.polygons),
        "raw_import_bounds_min": mn.tolist(), "raw_import_bounds_max": mx.tolist(),
        "raw_matrix_world": [list(r) for r in src.matrix_world]}
print("@@INFO", json.dumps(info))

def render(obj, name, view):
    cam_d = bpy.data.cameras.new("cam"); cam_d.type = 'ORTHO'
    cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam)
    c = (Vector(mn) + Vector(mx)) / 2 if obj is src else Vector((0, 0, 0))
    size = max(mx - mn) if obj is src else 260
    d = size * 3
    if view == "side":  cam.location = c + Vector((d, 0, 0)); cam.rotation_euler = (1.5708, 0, 1.5708)
    if view == "top":   cam.location = c + Vector((0, 0, d)); cam.rotation_euler = (0, 0, 0)
    cam_d.ortho_scale = size * 1.1; cam_d.clip_end = d * 4; cam_d.clip_start = 0.001
    sc.camera = cam
    sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'
    sc.render.resolution_x, sc.render.resolution_y = 1400, 800
    sc.render.filepath = os.path.join(REN, name); bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)

if render_only:
    os.makedirs(REN, exist_ok=True)
    render(src, "raw_side_fromPlusX.png", "side"); render(src, "raw_top.png", "top")
    sys.exit(0)

# MASTER: bake raw import transform, length axis -> Y, front -> -Y, scale to 240 mm, ground, center
ext = mx - mn
L_axis = int(np.argmax(ext))
assert L_axis == 1, f"expected length on Y after import, got axis {L_axis} ext {ext}"
s = TARGET_L / ext[1]
rot = Matrix.Identity(4) if front_sign == -1 else Matrix.Rotation(3.14159265358979, 4, 'Z')
src_coll = bpy.data.collections.new("00_SOURCE_LOCKED"); sc.collection.children.link(src_coll)
for c in src.users_collection: c.objects.unlink(src)
src_coll.objects.link(src); src.name = "SRC_Spitfire_v1_raw"; me.name = "SRC_Spitfire_v1_raw"
mas = src.copy(); mas.data = me.copy(); mas.name = mas.data.name = "MASTER_Spitfire_240"
m_coll = bpy.data.collections.new("01_MASTER_240"); sc.collection.children.link(m_coll); m_coll.objects.link(mas)
mas.data.transform(Matrix.Scale(s, 4) @ rot @ src.matrix_world); mas.matrix_world = Matrix.Identity(4)
co2 = np.empty(len(mas.data.vertices) * 3); mas.data.vertices.foreach_get("co", co2)
a, b = co2.reshape(-1, 3).min(0), co2.reshape(-1, 3).max(0)
off = Vector((-(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2, -a[2]))
mas.data.transform(Matrix.Translation(off)); mas.data.update()
mas.data.vertices.foreach_get("co", co2); a, b = co2.reshape(-1, 3).min(0), co2.reshape(-1, 3).max(0)
for o in (src, mas): o.hide_select = True
src.hide_set(True); src.hide_render = True
info.update({"scale_factor_raw_to_mm": s, "front_sign": front_sign, "master_bounds_min": a.tolist(), "master_bounds_max": b.tolist(),
             "master_dims_mm": (b - a).tolist()})
os.makedirs(os.path.join(ROOT, "Blender"), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "Blender", "Spitfire_Source.blend"), compress=True)
# WORK file: only a copy of master (source/master stay in Source blend)
work = mas.copy(); work.data = mas.data.copy(); work.name = work.data.name = "WORK_Spitfire_240"; work.hide_select = False
w_coll = bpy.data.collections.new("10_WORK"); sc.collection.children.link(w_coll); w_coll.objects.link(work)
for c in (src_coll, m_coll):
    for o in list(c.objects): bpy.data.objects.remove(o)
    bpy.data.collections.remove(c)
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "Blender", "Spitfire_Work_v001.blend"), compress=True)
info["glb_sha256_after"] = sha(GLB)
json.dump(info, open(os.path.join(ROOT, "Data", "init_baseline.json"), "w"), indent=1)
print("@@INFO", json.dumps(info))
