# Re-imports the finished GLBs in an empty scene: check renders + poster png/webp match (run by web_asset.py).
import bpy, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(__file__))
from bl_common import *

plan_p, OUT, sheet = args()
P = load_json(plan_p)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def pixels(name):
    im = bpy.data.images.load(os.path.join(OUT, name)); w, h = im.size
    a = np.empty(w * h * 4, dtype=np.float32); im.pixels.foreach_get(a)
    return (w, h), a.reshape(-1, 4)
s1, png = pixels("hero_poster.png"); s2, webp = pixels("hero_poster.webp")
solid = png[:, 3] > 0.9
diff = float(np.abs(png[solid, :3] - webp[solid, :3]).mean())
print(f"WA poster {s1}, {100 * (png[:, 3] > 0.5).mean():.0f}% opaque, corner alpha {png[[0, -1], 3].max():.2f}; webp {s2}, color diff from png {diff:.4f}")
if s1 != s2 or diff > 0.03: raise RuntimeError("webp does not match png")

def imp(f):
    bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, f))
    return list(bpy.context.selected_objects)
model = [o for o in imp(f"hero_{P['model_name']}.glb") if o.type == 'MESH']
bed = imp("hero_bed.glb")
heads = [imp(v["file"])[0] for v in P["head"]["variants"]]
top = max((o.matrix_world @ Vector(c)).z for o in model for c in o.bound_box)
size = max(o.dimensions.length for o in model)

sc.render.engine = eevee()
sc.view_settings.view_transform = P["poster"]["view_transform"]
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.5, 0.55, 1)
L = bpy.data.objects.new("k", bpy.data.lights.new("k", 'SUN')); L.data.energy = 3; L.rotation_euler = (0.8, 0, -0.7)
sc.collection.objects.link(L)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 50; cam.data.clip_start = size * 0.01; cam.data.clip_end = size * 50

def shot(tag, target, offset, res=(800, 800)):
    sc.render.resolution_x, sc.render.resolution_y = res
    cam.location = target + offset; point_at(cam, target)
    sc.render.filepath = f"{sheet}_check_{tag}.png"
    bpy.ops.render.render(write_still=True)

# scene: nozzle just above model top; straight front view shows the model faces the viewer
heads[0].location = (0, 0, top * 1.02)
for h in heads[1:]: h.hide_render = True
reach = max(top, max(o.dimensions.x for o in bed))
shot("scene", Vector((0, 0, top * 0.55)), Vector((0, -2.8, 0.4)) * reach)
# heads side by side
w = heads[0].dimensions.x
for i, h in enumerate(heads):
    h.hide_render = False; h.location = (i * w * 1.3, 0, 0)
for o in model + bed: o.hide_render = True
t = Vector(((len(heads) - 1) * w * 0.65, 0, w * 0.5))
shot("heads", t, Vector((-1.2, -2.6, 1.0)) * w * (1 + 0.5 * (len(heads) - 1)), (1200, 600))
