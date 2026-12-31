"""Workbench texture renders, one PNG per view per object.
Run: python -I hl.py <blend> render_views.py <out_dir> <Obj1,Obj2> [views=front,side,oblique] [tag]"""
import bpy, math, os, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
out, names = a[1], a[2].split(",")
views = (a[3] if len(a) > 3 else "front,side,oblique").split(","); tag = a[4] if len(a) > 4 else ""
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = os.environ.get("COLOR", "TEXTURE"); sh.show_cavity = True; sh.cavity_type = "BOTH"
sc.render.resolution_x = sc.render.resolution_y = 1400; sc.render.film_transparent = False
sc.world = sc.world or bpy.data.worlds.new("W"); sh.background_type = "VIEWPORT" if hasattr(sh, "background_type") else None
objs = [bpy.data.objects[n] for n in names]
for o in sc.objects: o.hide_render = o not in objs
pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
ctr = (lo + hi) / 2; size = max(hi - lo) * 1.1
if os.environ.get("ZOOM"): zx, zz, size = map(float, os.environ["ZOOM"].split(",")); ctr = Vector((zx, ctr.y, zz))
cam = bpy.data.objects.get("_Cam") or bpy.data.objects.new("_Cam", bpy.data.cameras.new("_Cam"))
if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
cam.data.type = "ORTHO"; cam.data.ortho_scale = size; cam.data.clip_end = 10000; sc.camera = cam
dirs = {"front": Vector((0, -1, 0)), "back": Vector((0, 1, 0)), "side": Vector((1, 0, 0)), "top": Vector((0, 0, 1)),
        "oblique": Vector((0.6, -1, 0.5)).normalized()}
for v in views:
    d = dirs[v]; cam.location = ctr + d * size * 3
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    p = os.path.join(out, f"{tag}{'_'.join(names)}_{v}.png"); sc.render.filepath = p
    bpy.ops.render.render(write_still=True); print("@@ render", p)
bpy.data.objects.remove(cam)
