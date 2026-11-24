# Workbench preview renders of the scene -> Renders/<name>_<view>.png (run inside Blender).
import bpy, math, os
from mathutils import Vector

OUT = r"D:\Blender\blender-mcp\Projects\Cat In Hat\Renders"
NAME = globals().get("PREVIEW_NAME", "preview")
TARGET = Vector(globals().get("PREVIEW_TARGET", (0, 10, 40)))
DIST = globals().get("PREVIEW_DIST", 260)
VIEWS = {"front34": (-35, 18), "side": (90, 5), "back34": (145, 25), "top": (0, 89)}

sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'
sc.display.shading.color_type = 'OBJECT'
sc.display.shading.show_cavity = True
sc.display.shading.show_shadows = False
sc.render.resolution_x, sc.render.resolution_y = 900, 900
sc.render.film_transparent = False
if not sc.world:                                   # file written via libraries.write has no World -> black bg
    sc.world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World"); sc.world.color = (0.05, 0.05, 0.05)
for o in bpy.data.objects:
    if o.name.endswith("Proxy"): o.color = (1, 0.3, 0.3, 1) if "Stripe" in o.name else (0.6, 0.6, 0.9, 1)
    elif "_Red" in o.name: o.color = (0.85, 0.08, 0.08, 1)
    elif "_Brass" in o.name or o.name.startswith("Rod_"): o.color = (0.78, 0.6, 0.25, 1)   # Rod_ = filament shafts
    elif "_Silver" in o.name: o.color = (0.82, 0.83, 0.86, 1)
    elif "_Dark" in o.name: o.color = (0.18, 0.12, 0.1, 1)
    elif o.type == 'MESH': o.color = (0.95, 0.95, 0.95, 1)

cam = bpy.data.objects.get("PreviewCam")
if not cam:
    cam = bpy.data.objects.new("PreviewCam", bpy.data.cameras.new("PreviewCam"))
    sc.collection.objects.link(cam)
cam.data.lens = 50
sc.camera = cam
for v, (az, el) in VIEWS.items():
    a, e = math.radians(az), math.radians(el)
    cam.location = TARGET + DIST * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.rotation_euler = (TARGET - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, f"{NAME}_{v}.png")
    bpy.ops.render.render(write_still=True)
print("done")
