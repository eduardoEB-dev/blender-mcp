import bpy, sys, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; npz, png = a[0], a[1]; c = Vector(map(float, a[2:5])); dv = Vector(map(float, a[5:8])).normalized(); size = float(a[8])
bpy.ops.wm.read_factory_settings(use_empty=True)
d = np.load(npz); V, F = d["V"], d["F"]
me = bpy.data.meshes.new("E"); me.from_pydata(V.tolist(), [], F.tolist()); me.update()
o = bpy.data.objects.new("E", me); bpy.context.scene.collection.objects.link(o); o.color = (0.3, 0.3, 0.33, 1)
if "pin" in d and len(a) > 9:
    col = me.color_attributes.new("c", "FLOAT_COLOR", "POINT"); p = d["pin"]
    col.data.foreach_set("color", np.where(p[:, None], [0.6, 0.2, 0.2, 1], [0.3, 0.3, 0.33, 1]).ravel())
sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "VERTEX" if len(a) > 9 else "OBJECT"; sc.render.resolution_x = sc.render.resolution_y = 700
cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.clip_end = 5000; cam.ortho_scale = size
co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
co.location = c + dv * 300; co.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = png; bpy.ops.render.render(write_still=True)
