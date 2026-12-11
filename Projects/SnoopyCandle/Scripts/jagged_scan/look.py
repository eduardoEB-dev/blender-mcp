# READ-ONLY flat renders around a point. Args: -- out ctr_x ctr_y ctr_z scale dirs(semicolon list of x,y,z)
import bpy, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--")+1:]; out = a[0]; ctr = Vector(tuple(map(float, a[1:4]))); scale = float(a[4])
sc = bpy.context.scene
for o in bpy.data.objects:
    if o.type == 'MESH':
        o.hide_render = not o.visible_get()
        if o.visible_get(): o.data.shade_flat()
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'SINGLE'
sc.render.resolution_x = 800; sc.render.resolution_y = 800
cam = bpy.data.objects.new("_c", bpy.data.cameras.new("_c")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = scale; cam.data.clip_end = 1e5
for i, s in enumerate(a[5].split(";")):
    d = Vector(tuple(map(float, s.split(",")))).normalized(); cam.location = ctr + d * 500
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = "%s_%d.png" % (out, i); bpy.ops.render.render(write_still=True)
print("RENDER", out)
