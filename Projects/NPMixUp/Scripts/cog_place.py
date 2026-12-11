"""Work/cog_world.npz -> NP7_Cog (collection Tripo_Cog, gold = NP5_Gold, live RibbonClip). Run via bx.py, then machine_build_backing.py + save_blend.py."""
import bpy, bmesh, numpy as np
d = np.load("G:/Blender/blender-mcp/Projects/NPMixUp/Work/cog_world.npz"); old = bpy.data.objects.get("NP7_Cog")
if old: m = old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(m)
me = bpy.data.meshes.new("NP7_Cog"); me.from_pydata(d["V"].tolist(), [], d["T"].tolist()); me.materials.append(bpy.data.materials["NP5_Gold"]); me.shade_flat()
col = bpy.data.collections.get("Tripo_Cog")
if col is None: col = bpy.data.collections.new("Tripo_Cog"); bpy.context.scene.collection.children.link(col)
o = bpy.data.objects.new("NP7_Cog", me); col.objects.link(o); o.color = bpy.data.objects["NP7_Machine"].color
q = o.modifiers.new("RibbonClip", "BOOLEAN"); q.operation = "DIFFERENCE"; q.object = bpy.data.objects["_ElfClip"]; q.solver = "MANIFOLD"
bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); b = bmesh.new(); b.from_mesh(e.to_mesh()); print("NP7_Cog clipped: tris", len(b.faces), "nonmanifold", sum(1 for x in b.edges if not x.is_manifold), "vol", round(b.calc_volume())); b.free(); e.to_mesh_clear()
