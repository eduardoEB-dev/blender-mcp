# Workbench previews of cup holder on bucket -> Pop Corn Bucket/Renders/<PREVIEW_NAME>_<view>.png
# Run inside Blender after cup_holder.py. Bucket color bands + CH parts (bands yellow, holder white, cup ref blue).
import bpy, math, os
from mathutils import Vector

OUT = r"G:\Blender\blender-mcp\Projects\Cat In Hat\Pop Corn Bucket\Renders"
TAG = globals().get("PB_TAG", "")
NAME = globals().get("PREVIEW_NAME", "cupholder" + TAG.lower())
SHOW_CUP = globals().get("SHOW_CUP", True)
OFF = {"": 400, "_X2D": 800}[TAG]
TARGET = Vector(globals().get("TARGET_REL", (60, 0, 70))) + Vector((OFF, 0, 0))
DIST = globals().get("DIST", {"": 650, "_X2D": 750}[TAG])
VIEWS = globals().get("VIEWS", {"front34": (-35, 18), "side": (0, 5), "top": (0, 89), "back34": (145, 25)})

sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'
sc.display.shading.color_type = 'OBJECT'
sc.display.shading.show_cavity = True
sc.render.resolution_x, sc.render.resolution_y = 1000, 800
hidden = {}
for o in sc.objects:
    mine = (o.name.startswith("PB%s_" % TAG) or o.name.startswith("CH%s_" % TAG)) and (TAG or "_X2D_" not in o.name)
    show = (mine and (SHOW_CUP or "CupRef" not in o.name)) or o.type == 'CAMERA'
    hidden[o.name] = o.hide_render
    o.hide_render = not show
    if show and o.type == 'MESH':
        o.color = ((0.85, 0.08, 0.08, 1) if "_Red" in o.name else (0.95, 0.95, 0.95, 1) if o.name.startswith("PB") else
                   (0.3, 0.45, 0.9, 0.35) if "CupRef" in o.name else (0.95, 0.8, 0.2, 1) if "Band" in o.name else
                   (0.6, 0.85, 0.6, 1))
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
