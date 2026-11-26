import bpy, os, math
import mathutils

sc = bpy.context.scene
prev_cam = sc.camera
prev_engine = sc.render.engine
prev_resx, prev_resy = sc.render.resolution_x, sc.render.resolution_y
prev_fps = sc.render.fps

# ---- temp camera ----
cam_data = bpy.data.cameras.new("_tmpBridgeCam")
cam = bpy.data.objects.new("_tmpBridgeCam", cam_data)
sc.collection.objects.link(cam)
cam_data.lens = 50.0
cam.location = (461.0, -200.0, 245.0)
target = mathutils.Vector((461.0, -55.0, 232.0))
d = target - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

sc.camera = cam
sc.render.resolution_x = 800
sc.render.resolution_y = 800

out_dir = "G:/Blender/blender-mcp/Projects/SnoopyCandle/Renders/2026-11-24_eye-bridge"
os.makedirs(out_dir, exist_ok=True)
out_bridge = os.path.join(out_dir, "bridge.png")
out_ref = os.path.join(out_dir, "reference.png")

def render_to(path):
    sc.render.filepath = path
    try:
        bpy.ops.render.render(write_still=True)
    finally:
        pass
    return os.path.exists(path), path

# engine
engines = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
print("engines:", engines)
# prefer EEVEE for solid-ish look with eyes visible; fall back to workbench
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "WORKBENCH"):
    if eng in engines:
        sc.render.engine = eng
        break
print("using engine:", sc.render.engine)

ok1, p1 = render_to(out_bridge)
print("BRIDGE", p1, ok1)

# reference view: lower-eye area with yellow band
cam.location = (485.0, -185.0, 225.0)
target2 = mathutils.Vector((485.0, -52.0, 232.0))
d2 = target2 - cam.location
cam.rotation_euler = d2.to_track_quat('-Z', 'Y').to_euler()

ok2, p2 = render_to(out_ref)
print("REF", p2, ok2)

# cleanup
bpy.data.objects.remove(cam, do_unlink=True)
bpy.data.cameras.remove(cam_data)
sc.camera = prev_cam
sc.render.resolution_x = prev_resx
sc.render.resolution_y = prev_resy
print("CLEANUP_DONE")
