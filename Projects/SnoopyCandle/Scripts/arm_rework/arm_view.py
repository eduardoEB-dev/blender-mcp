# READ-ONLY: render one arm alone (flat), inner side (facing body) + outer side; mark faces inside body region in report
import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--")+1:]; ARM = a[0]; out = a[1]
sc = bpy.context.scene
for o in bpy.data.objects:
    if o.type == 'MESH': o.hide_render = o.name != ARM
arm = bpy.data.objects[ARM]; arm.data.shade_flat()
co = [arm.matrix_world @ Vector(c) for c in arm.bound_box]
ctr = sum(co, Vector()) / 8; size = max((max(p[i] for p in co) - min(p[i] for p in co)) for i in range(3))
body = Vector((463, -10, ctr.z)); inward = (body - ctr); inward.z = 0; inward.normalize()
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'SINGLE'
sc.render.resolution_x = 800; sc.render.resolution_y = 800
cam = bpy.data.objects.new("_c", bpy.data.cameras.new("_c")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = size * 1.15; cam.data.clip_end = 1e5
for tag, d in (("inner", inward), ("outer", -inward), ("front", Vector((0, -1, 0.15)))):
    d = Vector(d).normalized(); cam.location = ctr + d * 600
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = "%s_%s.png" % (out, tag); bpy.ops.render.render(write_still=True)
print("RENDER", out)
