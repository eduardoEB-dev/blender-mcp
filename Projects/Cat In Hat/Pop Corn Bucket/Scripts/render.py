# Workbench preview renders of the popcorn bucket (color bands only, rest of scene hidden)
# -> Pop Corn Bucket/Renders/<name>_<view>.png. Run inside Blender after bucket.py.
import bpy, math, os
from mathutils import Vector

OUT = r"G:\Blender\blender-mcp\Projects\Cat In Hat\Pop Corn Bucket\Renders"
TAG = globals().get("PB_TAG", "")
NAME = globals().get("PREVIEW_NAME", "bucket" + TAG.lower())
TARGET = Vector({"": (400, 0, 80), "_X2D": (800, 0, 90)}[TAG])
DIST = {"": 520, "_X2D": 600}[TAG]
VIEWS = {"front34": (-35, 18), "side": (90, 5), "top34": (20, 55), "under": (0, -35)}

sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'
sc.display.shading.color_type = 'OBJECT'
sc.display.shading.show_cavity = True
sc.render.resolution_x, sc.render.resolution_y = 900, 900
hidden = {}
for o in sc.objects:
    show = o.name.startswith("PB%s_" % TAG) or o.type == 'CAMERA'
    hidden[o.name] = o.hide_render
    o.hide_render = not show
    if show and o.type == 'MESH':
        o.color = (0.85, 0.08, 0.08, 1) if "_Red" in o.name else (0.95, 0.95, 0.95, 1)
cam = bpy.data.objects.get("PreviewCam")
cam.data.lens = 50
sc.camera = cam
for v, (az, el) in VIEWS.items():
    a, e = math.radians(az), math.radians(el)
    cam.location = TARGET + DIST * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.rotation_euler = (TARGET - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, f"{NAME}_{v}.png")
    bpy.ops.render.render(write_still=True)
for n, h in hidden.items(): sc.objects[n].hide_render = h
print("done")
