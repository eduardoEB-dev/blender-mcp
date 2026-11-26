# Workbench preview renders -> Renders/<name>_<view>.png (run inside Blender).
# Globals: PREVIEW_NAME, PREVIEW_TARGET, PREVIEW_DIST, PREVIEW_VIEWS
import bpy, math, os
from mathutils import Vector

OUT = r"G:\Blender\blender-mcp\Projects\Staff\Renders"
os.makedirs(OUT, exist_ok=True)
NAME = globals().get("PREVIEW_NAME", "preview")
TARGET = Vector(globals().get("PREVIEW_TARGET", (0, 0, 700)))
DIST = globals().get("PREVIEW_DIST", 250)
VIEWS = globals().get("PREVIEW_VIEWS", {"front34": (-35, 18), "front": (0, 0), "side": (90, 0), "top34": (-30, 60), "below": (-30, -40)})

sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'
sc.display.shading.color_type = 'OBJECT'
sc.display.shading.show_cavity = True
sc.display.shading.show_shadows = False
sc.render.resolution_x, sc.render.resolution_y = 900, 900
if not sc.world:
    sc.world = bpy.data.worlds.new("World")
sc.world.color = (0.05, 0.05, 0.05)
cam = bpy.data.objects.get("PreviewCam")
if not cam:
    cam = bpy.data.objects.new("PreviewCam", bpy.data.cameras.new("PreviewCam"))
    sc.collection.objects.link(cam)
cam.data.lens = 50; cam.data.clip_end = 5000
sc.camera = cam
for v, (az, el) in VIEWS.items():
    a, e = math.radians(az), math.radians(el)
    cam.location = TARGET + DIST * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.rotation_euler = (TARGET - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, f"{NAME}_{v}.png")
    bpy.ops.render.render(write_still=True)
print("done")
