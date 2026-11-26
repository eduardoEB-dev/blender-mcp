# Temp: eye perimeter overview render (no save of blend)
import bpy, math, os
from mathutils import Vector

scene = bpy.context.scene

# --- visibility: only the known-good V5 set ---
show = ["_TMP_Head_V5SmoothEyes_UpperFace",
        "V5_EyeL_dome", "V5_EyeR_dome",
        "V5_EyeL_black", "V5_EyeR_black",
        "_TMP_V5_EyeL_SmoothJoin", "_TMP_V5_EyeR_SmoothJoin"]
for o in bpy.data.objects:
    if o.type not in ('MESH',):
        continue
    o.hide_render = o.name not in show

# --- temp lights ---
def mk_light(name, loc, rot, energy, size, color=(1,1,1)):
    d = bpy.data.lights.new(name, 'AREA')
    d.energy = energy
    d.size = size
    d.color = color
    o = bpy.data.objects.new(name, d)
    scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    return o

mk_light("_TMP_Key",  (463, -260, 380), (math.radians(55), 0, 0), 3500, 120, (1,1,1))
mk_light("_TMP_Fill", (463, -180, 120), (math.radians(95), 0, 0), 900, 90, (0.9,0.93,1))
mk_light("_TMP_Rim",  (463, 60, 320),   (math.radians(-50), 0, math.radians(180)), 800, 60, (1,0.95,0.9))

# --- temp camera ---
cd = bpy.data.cameras.new("_TMP_OverviewCam")
co = bpy.data.objects.new("_TMP_OverviewCam", cd)
scene.collection.objects.link(co)
cd.lens = 55
co.location = (463.0, -150.0, 252.0)   # in front of face (face normal -y), slightly above eye mid
# aim at center of both eyes + a bit up to include marks above
target = Vector((463.0, -52.0, 252.0))
direction = target - co.location
co.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
scene.camera = co

# --- render settings ---
scene.render.engine = 'BLENDER_EEVEE'
try:
    scene.eevee.shading.mode = 'SOLID'
except Exception as e:
    pass
scene.render.resolution_x = 1600
scene.render.resolution_y = 1600
scene.render.resolution_percentage = 100
scene.render.film_transparent = False
scene.view_settings.view_transform = 'Standard'

out_dir = r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Renders\2026-11-24_eye-perimeter"
os.makedirs(out_dir, exist_ok=True)
out_path = os.path.join(out_dir, "perimeter_overview.png")
scene.render.filepath = out_path
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'

bpy.ops.render.render(write_still=True)
print("RENDER_DONE " + out_path)
