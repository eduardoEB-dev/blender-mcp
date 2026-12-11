# Flat-shaded close-up of nose: front + 3/4. Args: -- <out_prefix> [nose_object_name]
import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--")+1:]; out = a[0]; NOSE = a[1] if len(a) > 1 else "_TMP_V5_PlushNose_BackSmooth"
sc = bpy.context.scene
for o in bpy.data.objects:
    if o.type == 'MESH':
        o.hide_render = not o.visible_get()
        if o.visible_get(): o.data.shade_flat()
if NOSE != "_TMP_V5_PlushNose_BackSmooth": bpy.data.objects["_TMP_V5_PlushNose_BackSmooth"].hide_render = True
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'SINGLE'
sc.render.resolution_x = 900; sc.render.resolution_y = 650
cam = bpy.data.objects.new("_vc", bpy.data.cameras.new("_vc")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 42; cam.data.clip_end = 5000
ctr = Vector((462.9, -85, 224))
for tag, d in (("front", Vector((0, -1, 0.15))), ("q34", Vector((0.7, -0.7, 0.25))), ("low", Vector((-0.3, -0.8, -0.5)))):
    d.normalize(); cam.location = ctr + d * 300
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = "%s_%s.png" % (out, tag); bpy.ops.render.render(write_still=True)
print("RENDER", out)
