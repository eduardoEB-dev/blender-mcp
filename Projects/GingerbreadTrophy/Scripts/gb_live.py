"""LIVE Blender (socket 9876): python G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/bx.py G:/Blender/blender-mcp/Projects/GingerbreadTrophy/Scripts/gb_live.py
Loads the current STLs into the open GingerbreadTrophy.blend + saves: Boy_v2 Black/Red meshes <- STL/Boy (v6); collection Base <- STL/Base/GB_Base.stl
(placed so the boy's feet sit in the pockets); collection Plaque <- STL/Plaque/*.stl if present (placed in the plaque pocket). Re-run = refresh."""
import bpy, json, os, glob, numpy as np
from mathutils import Matrix, Vector
P = "G:/Blender/blender-mcp/Projects/GingerbreadTrophy/"
assert bpy.data.filepath.replace("\\", "/").endswith("GingerbreadTrophy/Blender/GingerbreadTrophy.blend"), bpy.data.filepath
def stl_mesh(path, name):
    b = open(path, "rb").read(); n = np.frombuffer(b[80:84], "<u4")[0]
    a = np.frombuffer(b[84:84 + n * 50], np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))["v"].reshape(-1, 3).astype(float)
    v, idx = np.unique(a.round(5), axis=0, return_inverse=True)
    me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], idx.reshape(-1, 3).tolist()); me.update(); return me
def mat(name, rgb):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.diffuse_color = (*rgb, 1); return m
def put(coll, name, me, col, loc=(0, 0, 0), rot=None):
    c = bpy.data.collections.get(coll) or bpy.data.collections.new(coll)
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    o = bpy.data.objects.get(name)
    if o: old = o.data; o.data = me; bpy.data.meshes.remove(old)
    else: o = bpy.data.objects.new(name, me); c.objects.link(o)
    o.matrix_world = Matrix.Translation(loc) @ (rot or Matrix()); o.color = (*col, 1); me.materials.clear(); me.materials.append(mat("GB_" + name, col)); return o
out = []
for o in [o for o in bpy.data.collections["Boy_v2"].objects if "_Black_" in o.name or "_Red_" in o.name]:      # v6 domes
    f = P + "STL/Boy/" + o.name.replace("v2_", "").split(".")[0] + ".stl"
    if os.path.exists(f):
        old = o.data; me = stl_mesh(f, o.name); me.materials.clear(); [me.materials.append(m) for m in old.materials]; o.data = me; bpy.data.meshes.remove(old); out.append(o.name)
J = json.load(open(P + "Work/gb_base.json")); bo = Vector(J["body_offset"]); L = -bo                       # base moved so the body (feet z 0) sits in it
put("Base", "GB_Base", stl_mesh(P + "STL/Base/GB_Base.stl", "GB_Base"), (0.04, 0.26, 0.09), L)
cols = {"Plate": (0.95, 0.90, 0.75), "Frame": (0.80, 0.05, 0.04), "Text": (0.04, 0.26, 0.09)}
if "plaque" in J:
    q = J["plaque"]; R = Matrix.Translation(Vector(q["centre"]) + L) @ Matrix(q["rot"]).to_4x4()
    for f in glob.glob(P + "STL/Plaque/GB_Plaque_*.stl"):
        k = os.path.basename(f)[10:-4]; put("Plaque", "GB_Plaque_" + k, stl_mesh(f, "GB_Plaque_" + k), cols.get(k.split("_")[0], (0.5, 0.5, 0.5)), rot=R)
bpy.ops.wm.save_mainfile()
print("LIVE OK v6:", len(out), "plaque", len(glob.glob(P + "STL/Plaque/GB_Plaque_*.stl")), "base at", tuple(round(v, 2) for v in L), "saved", bpy.data.filepath)
