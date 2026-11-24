# restore Remix vertex coords from Blender/SnoopyCandle_prerim.blend (same topology)
import numpy as np
P = globals().get("SRC", r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Blender\SnoopyCandle_prerim.blend")
with bpy.data.libraries.load(P) as (src, dst): dst.meshes = [bpy.data.objects["Remix"].data.name]
m0 = dst.meshes[0]; me = bpy.data.objects["Remix"].data
assert len(m0.vertices) == len(me.vertices)
c = np.empty(len(me.vertices) * 3); m0.vertices.foreach_get("co", c); me.vertices.foreach_set("co", c); me.update()
bpy.data.meshes.remove(m0); print("restored")
