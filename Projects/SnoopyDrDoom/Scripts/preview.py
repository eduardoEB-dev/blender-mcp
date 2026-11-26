# Workbench preview renders -> Renders/<name>_<view>.png (run inside Blender).
# Globals: PREVIEW_NAME, PREVIEW_TARGET, PREVIEW_DIST, PREVIEW_VIEWS
import bpy, math, os
from mathutils import Vector

OUT = r"G:\Blender\blender-mcp\Projects\SnoopyDrDoom\Renders"
os.makedirs(OUT, exist_ok=True)
NAME = globals().get("PREVIEW_NAME", "preview")
TARGET = Vector(globals().get("PREVIEW_TARGET", (0, 0, 120)))
DIST = globals().get("PREVIEW_DIST", 700)
VIEWS = globals().get("PREVIEW_VIEWS", {"front34": (-35, 15), "front": (0, 0), "side": (90, 0), "top": (0, 89)})

sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'
sc.display.shading.color_type = 'OBJECT'
sc.display.shading.show_cavity = True
sc.display.shading.show_shadows = False
sc.render.resolution_x, sc.render.resolution_y = 900, 900
if not sc.world:
    sc.world = bpy.data.worlds.new("World")
sc.world.color = (0.18, 0.18, 0.2)
cam = bpy.data.objects.get("PreviewCam")
if not cam:
    cam = bpy.data.objects.new("PreviewCam", bpy.data.cameras.new("PreviewCam"))
    sc.collection.objects.link(cam)
cam.data.type = 'ORTHO'; cam.data.ortho_scale = globals().get("PREVIEW_ORTHO", 280); cam.data.clip_end = 5000
sc.camera = cam
for ob in bpy.data.objects:
    if ob.type == "MESH": ob.hide_render = ob.name.startswith(("Src_", "Ref_", "_")) and ob.name != globals().get("PREVIEW_ONLY")
    if globals().get("PREVIEW_ONLY"): ob.hide_render = ob.name != PREVIEW_ONLY
for v, (az, el) in VIEWS.items():
    a, e = math.radians(az), math.radians(el)
    cam.location = TARGET + DIST * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.rotation_euler = (TARGET - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, f"{NAME}_{v}.png")
    bpy.ops.render.render(write_still=True)
print("done")
