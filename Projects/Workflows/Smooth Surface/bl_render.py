# Headless 6-view flat-shaded render of an npz mesh (V, F). Flat shading shows every bump.
#   blender -b --factory-startup --python bl_render.py -- <mesh.npz> <out_prefix>
import bpy, sys
import numpy as np
from mathutils import Vector

npz, pre = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
d = np.load(npz); V, F = d["V"], d["F"]
me = bpy.data.meshes.new("E"); me.from_pydata(V.tolist(), [], F.tolist()); me.update()
o = bpy.data.objects.new("E", me); bpy.context.scene.collection.objects.link(o); o.color = (0.3, 0.3, 0.33, 1)
sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; sc.display.shading.light = "STUDIO"
sc.display.shading.color_type = "OBJECT"; sc.render.resolution_x = sc.render.resolution_y = 700
cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.clip_end = 5000
co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
c = Vector(((V.min(0) + V.max(0)) / 2).tolist()); size = float((V.max(0) - V.min(0)).max()) * 1.15
for nm, dv in [("xneg", (-1, 0, 0)), ("xpos", (1, 0, 0)), ("front", (0, -1, 0)), ("back", (0, 1, 0)),
               ("top", (0, 0.01, 1)), ("bottom", (0, 0.01, -1))]:
    dv = Vector(dv).normalized(); co.location = c + dv * size * 5; cam.ortho_scale = size
    co.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = pre + "_" + nm + ".png"; bpy.ops.render.render(write_still=True)
