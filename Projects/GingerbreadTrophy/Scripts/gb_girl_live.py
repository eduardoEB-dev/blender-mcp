"""LIVE Blender (socket 9876): python G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/bx.py G:/Blender/blender-mcp/Projects/GingerbreadTrophy/Scripts/gb_girl_live.py
Loads STL/Girl/*.stl (gb_girl.py output) into collection Girl_v5 at x GX (beside the boy), + linked copies of GB_Base / GB_Plaque_* under her. Saves. Re-run = refresh."""
import bpy, glob, os, numpy as np
from mathutils import Vector
P = "G:/Blender/blender-mcp/Projects/GingerbreadTrophy/"; GX = -95.0
assert bpy.data.filepath.replace("\\", "/").endswith("GingerbreadTrophy/Blender/GingerbreadTrophy.blend"), bpy.data.filepath
def stl_mesh(path, name):
    b = open(path, "rb").read(); n = np.frombuffer(b[80:84], "<u4")[0]
    a = np.frombuffer(b[84:84 + n * 50], np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))["v"].reshape(-1, 3).astype(float)
    v, idx = np.unique(a.round(5), axis=0, return_inverse=True)
    me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], idx.reshape(-1, 3).tolist()); me.update()
    me.set_sharp_from_angle(angle=0.6)              # smooth by angle (~34 deg): cut seams stay sharp (all-smooth showed fake jagged teeth at the seams)
    return me
def mat(name, rgb):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.diffuse_color = (*rgb, 1)
    m.use_nodes = True; bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf: bsdf.inputs["Base Color"].default_value = (*rgb, 1); bsdf.inputs["Roughness"].default_value = 0.5
    return m
COL = {"Body": (0.55, 0.28, 0.10), "Black": (0.03, 0.03, 0.03), "Red": (0.8, 0.05, 0.04), "White": (0.95, 0.92, 0.84), "DressWhite": (0.95, 0.92, 0.84)}
c = bpy.data.collections.get("Girl_v5") or bpy.data.collections.new("Girl_v5")
if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
for o in list(c.objects):
    me = o.data; bpy.data.objects.remove(o)
    if me and me.users == 0: bpy.data.meshes.remove(me)
n = 0
for f in sorted(glob.glob(P + "STL/Girl/*.stl")):
    name = os.path.basename(f)[:-4]; k = name.split("_")[1]
    o = bpy.data.objects.new(name, stl_mesh(f, name)); c.objects.link(o); o.location = (GX, 0, 0)
    col = COL.get(k, COL["Body"]); o.color = (*col, 1); o.data.materials.append(mat("GB_Girl_" + k, col)); n += 1
for src in [o for o in bpy.data.objects if o.name == "GB_Base" or o.name.startswith("GB_Plaque_")]:
    o = bpy.data.objects.new("Girl_" + src.name, src.data); c.objects.link(o); o.matrix_world = src.matrix_world.copy(); o.location.x += GX; o.color = src.color
bpy.ops.wm.save_mainfile()
print("GIRL LIVE OK:", n, "parts at x", GX, "+ base/plaque copies; saved", bpy.data.filepath)
